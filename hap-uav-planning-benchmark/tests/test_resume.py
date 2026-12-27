"""Real native transitions and optimizer states across administrative pauses.

Short diagnostic horizons below are explicit test fixtures, never reported as
complete production missions or research training-budget results.
"""
from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
import torch

from hap_uav_cvqkd.resources import config as native_config
from hap_benchmark.environment import Environment, candidate_batch
from hap_benchmark.neural import Learner, sample_from_batch
from hap_benchmark.training import (
    CompactNStep, _pack_observation, _unpack_observation, load_for_inference,
    load_training_checkpoint, run_training,
)


def diagnostic_provider(episode, stream):
    tape = np.zeros((6, 50, 50), dtype=np.uint8)
    tape[:, :5, :5] = 1
    return dict(scenario_id=f"diagnostic-only-{episode}-{stream}", tape=tape, max_steps=5)


def tiny_config(method):
    return dict(method=method, target_steps=17, seed=227,
                reward="potential", alpha=1.0, checkpoint_every=6,
                replay_capacity=32, batch=2, before_learning=2,
                update_each_env_steps=1, sync_each_env_steps=4,
                steps_per_stream=2, rollout_transitions=6,
                epochs=2, minibatch=3,
                scenario_manifest_hash="explicit-short-diagnostic-fixture-v1")


class ResumeTests(unittest.TestCase):
    def assert_nested_equal(self, left, right):
        self.assertIs(type(left), type(right))
        if isinstance(left, torch.Tensor):
            self.assertTrue(torch.equal(left, right))
        elif isinstance(left, np.ndarray):
            np.testing.assert_array_equal(left, right)
        elif isinstance(left, dict):
            self.assertEqual(left.keys(), right.keys())
            for key in left:
                self.assert_nested_equal(left[key], right[key])
        elif isinstance(left, (tuple, list)):
            self.assertEqual(len(left), len(right))
            for a, b in zip(left, right, strict=True):
                self.assert_nested_equal(a, b)
        else:
            self.assertEqual(left, right)

    def test_all_five_optimizer_and_environment_continuations_are_exact(self):
        for method in ("a2c", "dqn", "ppo", "d3qn", "sac"):
            with self.subTest(method=method), tempfile.TemporaryDirectory() as tmp:
                full, sliced = Path(tmp) / "full", Path(tmp) / "sliced"
                cfg = tiny_config(method)
                a = run_training(cfg, full, diagnostic_provider)
                p = run_training(cfg, sliced, diagnostic_provider, max_new_steps=5)
                self.assertEqual(p["status"], "PAUSED")
                self.assertEqual(p["target_steps"], 17)
                if method in {"a2c", "ppo"}:
                    self.assertGreater(p["partial_rollout_transitions"], 0)
                if method == "d3qn":
                    self.assertEqual(p["pending_nstep_transitions"], 0)  # true diagnostic end at step 5
                run_training(cfg, sliced, diagnostic_provider, max_new_steps=4)
                b = run_training(cfg, sliced, diagnostic_provider)
                self.assertEqual((a["steps"], b["steps"]), (17, 17))
                self.assertEqual(a["updates"], b["updates"])
                self.assertGreater(a["updates"], 0)
                left, right = load_training_checkpoint(full), load_training_checkpoint(sliced)
                for key in ("learner", "replay", "nstep", "rollouts", "envs", "rng",
                            "episodes", "scenario_ids", "steps", "updates", "completed_episodes"):
                    self.assert_nested_equal(left[key], right[key])
                self.assertEqual((full / "training_log.jsonl").read_bytes(),
                                 (sliced / "training_log.jsonl").read_bytes())
                # Deployment exports only the actual action scorer; predictions
                # remain exactly equal to the full optimizer checkpoint.
                deployed = load_for_inference(sliced)
                native = Learner(method, deployed.state_dim, cfg["seed"], cfg.get("lr", 3e-4))
                native.load_state_dict(right["learner"])
                _, env = diagnostic_provider(0, 0)["scenario_id"], Environment(
                    diagnostic_provider(0, 0)["tape"], max_steps=5)
                sample = sample_from_batch(candidate_batch(env.observation()))
                self.assertEqual(deployed.act(sample), native.act(sample))
                self.assertFalse(hasattr(deployed, "optimizer"))
                self.assertFalse(hasattr(deployed, "q1"))
                # Repeating resume after completion leaves the frozen export alone.
                old_pointer = (sliced / "checkpoint.json").read_bytes()
                run_training(cfg, sliced, diagnostic_provider)
                self.assertEqual(old_pointer, (sliced / "checkpoint.json").read_bytes())

    def test_snapshot_reconstruction_preserves_dense_candidate_features(self):
        for blocked in (0, 1):
            tape = np.full((3, 50, 50), blocked, dtype=np.uint8)
            cfg = replace(native_config(), energy_j=180000.0)  # labeled fixture override
            env = Environment(tape, cfg=cfg, max_steps=2)
            obs = env.observation()
            reconstructed = _unpack_observation(_pack_observation(obs))
            before, after = candidate_batch(obs), candidate_batch(reconstructed)
            np.testing.assert_array_equal(before.features, after.features)
            np.testing.assert_array_equal(before.state, after.state)
            for name in ("q", "feasible", "E", "candidate_predicted_blockage"):
                np.testing.assert_array_equal(before.record[name], after.record[name])

    def test_pending_nstep_is_not_flushed_at_administrative_boundary(self):
        queue = CompactNStep(3)
        self.assertEqual(queue.append((b"a", 0, 1., b"b", False, 1.)), [])
        state = queue.state_dict()
        restored = CompactNStep(3)
        restored.load_state_dict(state)
        self.assertEqual(restored.append((b"b", 0, 2., b"c", False, 1.)), [])
        result = restored.append((b"c", 0, 3., None, True, 1.))
        self.assertEqual([x[2] for x in result], [6., 5., 3.])
        self.assertTrue(all(x[4] for x in result))

    def test_changed_configuration_and_corrupted_checkpoint_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = tiny_config("dqn")
            run_training(cfg, tmp, diagnostic_provider, max_new_steps=3)
            with self.assertRaisesRegex(ValueError, "identity changed"):
                run_training(dict(cfg, lr=1e-4), tmp, diagnostic_provider)
            pointer = json.loads((Path(tmp) / "checkpoint.json").read_text())
            path = Path(tmp) / pointer["file"]
            with path.open("r+b") as handle:
                handle.seek(-1, 2)
                handle.write(b"!")
            with self.assertRaisesRegex(ValueError, "checksum"):
                run_training(cfg, tmp, diagnostic_provider)

    def test_abandoned_log_suffix_is_archived_not_repeated(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = tiny_config("dqn")
            run_training(cfg, tmp, diagnostic_provider, max_new_steps=3)
            logfile = Path(tmp) / "training_log.jsonl"
            with logfile.open("ab") as handle:
                handle.write(b'{"uncheckpointed_attempt":true}\n')
            run_training(cfg, tmp, diagnostic_provider, max_new_steps=1)
            archives = list(Path(tmp).glob("interrupted-log-attempt-*.jsonl"))
            self.assertEqual(len(archives), 1)
            self.assertIn(b"uncheckpointed_attempt", archives[0].read_bytes())
            self.assertNotIn(b"uncheckpointed_attempt", logfile.read_bytes())

    def test_interrupted_final_export_recovers_without_learning_again(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = tiny_config("d3qn")
            result = run_training(cfg, tmp, diagnostic_provider)
            before = load_training_checkpoint(tmp)
            progress_path = Path(tmp) / "progress.json"
            progress = json.loads(progress_path.read_text(encoding="utf-8"))
            progress.pop("model_sha256")
            progress_path.write_text(json.dumps(progress), encoding="utf-8")
            (Path(tmp) / "model.pt").unlink()  # Simulate export not yet committed.
            recovered = run_training(cfg, tmp, diagnostic_provider)
            after = load_training_checkpoint(tmp)
            self.assertEqual(result["steps"], recovered["steps"])
            self.assertEqual(result["updates"], recovered["updates"])
            self.assert_nested_equal(before["learner"], after["learner"])
            self.assert_nested_equal(before["rng"], after["rng"])
            self.assertIsNotNone(load_for_inference(tmp))


if __name__ == "__main__":
    unittest.main()
