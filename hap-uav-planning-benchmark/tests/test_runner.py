"""Closed-loop integration contracts using explicitly shortened unit missions.

The frozen physical configuration and an exposed representative weather prefix
are preserved. Only the diagnostic horizon is monkeypatched to keep tests small;
these temporary unit artifacts are never experiment/evaluation observations.
"""
from __future__ import annotations

import csv
import gzip
from pathlib import Path
import pickle
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from hap_uav_cvqkd.cloud.weather import representative
from hap_uav_cvqkd.learning.base_features import Observation
from hap_uav_cvqkd.learning.ranker import load_frozen, frozen_selection
from hap_uav_cvqkd.planning.eaceg import select_eaceg
from hap_uav_cvqkd.planning.ltr_eaceg import select
from hap_uav_cvqkd.qkd import terminal_key

from hap_benchmark.environment import Environment, STATE_DIM, candidate_batch
from hap_benchmark.policies import NativePolicy
from hap_benchmark.runner import export_split, run_mission


def identity(method="ltr_v1", cell="diagnostic-unit-cell"):
    return dict(cell_id=cell, env_index=1, coverage_pct=40, method=method, rep=1,
                protocol_id="unit-test-not-study-results", weather_root="exposed-unit-prefix",
                scenario_id="representative-p40-unit-prefix", config_id="unit-native-config",
                rep_id="unit-fixed-frozen", rng_seed=42)


class RunnerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tape = representative(40)[:17].copy()

    def diagnostic_environment(self, tape):
        return Environment(tape, max_steps=16)

    def run_short(self, *args, **kwargs):
        with patch("hap_benchmark.runner.Environment", side_effect=self.diagnostic_environment):
            return run_mission(*args, **kwargs)

    def test_native_adapters_preserve_frozen_scores_and_action(self):
        obs = self.diagnostic_environment(self.tape).observation()
        native = Observation(obs.q, obs.remaining_j, obs.heading_rad, obs.slot, obs.past_clear_slots)
        spec = frozen_selection()["selected_hybrid"]
        direct_ltr = select(native, obs.current, load_frozen(), **{
            key: spec[key] for key in ("kind", "policy", "horizon", "schema", "threshold")})
        direct_ea = select_eaceg(obs.q, obs.remaining_j, obs.heading_rad, obs.current)
        for method, expected in (("ltr_v1", direct_ltr), ("eaceg", direct_ea)):
            actual = NativePolicy(method).act(obs)
            self.assertEqual(actual["selected"], expected["selected"])
            for field in ("q", "E", "feasible", "candidate_predicted_blockage"):
                np.testing.assert_array_equal(actual[field], expected[field])
            if method == "ltr_v1":
                np.testing.assert_array_equal(actual["rank_scores"], expected["rank_scores"])
                np.testing.assert_array_equal(actual["score_indices"], expected["score_indices"])
                self.assertEqual(actual["rank_margin"], expected["rank_margin"])
                self.assertEqual(actual["AI_override"], expected["AI_override"])

    def test_native_pause_resume_has_identical_path_actions_key_and_scores(self):
        with tempfile.TemporaryDirectory() as directory:
            direct = Path(directory) / "direct"
            resumed = Path(directory) / "resumed"
            ident = identity()
            whole = self.run_short(direct, "smoke", ident, NativePolicy("ltr_v1"), self.tape,
                                   checkpoint_every=3)
            partial = self.run_short(resumed, "smoke", ident, NativePolicy("ltr_v1"), self.tape,
                                     checkpoint_every=3, max_new_steps=7)
            self.assertEqual(partial["status"], "partial")
            self.assertEqual(partial["completed_slots"], 7)
            self.assertNotIn("key_gbit", partial)
            checkpoint = Path(partial["checkpoint"])
            self.assertFalse((checkpoint.parent / "receipt.json").exists())
            with checkpoint.open("rb") as stream:
                paused = pickle.load(stream)
            self.assertFalse(paused["environment"]["done"])
            self.assertEqual(len(paused["decisions"]), 7)
            final = self.run_short(resumed, "smoke", ident, NativePolicy("ltr_v1"), self.tape,
                                   checkpoint_every=3)
            self.assertEqual(final["status"], "ok")
            for field in ("key_gbit", "energy_j", "duration_s", "clear_s", "blockage_ratio", "termination_reason"):
                self.assertEqual(final["row"][field], whole["row"][field])
            path_a, path_b = direct / whole["row"]["trajectory_path"], resumed / final["row"]["trajectory_path"]
            with np.load(path_a, allow_pickle=False) as a, np.load(path_b, allow_pickle=False) as b:
                for field in ("q", "energy", "remaining", "actual", "headings", "selected", "clear_total", "candidate_count", "feasible_count", "dense"):
                    np.testing.assert_array_equal(a[field], b[field])
                bits, _, _ = terminal_key(b["q"], b["actual"])
                self.assertEqual(final["row"]["key_gbit"], bits / 1e9)
            with gzip.open(path_a.parent / "decisions.csv.gz", "rt", encoding="utf-8", newline="") as stream:
                rows_a = list(csv.DictReader(stream))
            with gzip.open(path_b.parent / "decisions.csv.gz", "rt", encoding="utf-8", newline="") as stream:
                rows_b = list(csv.DictReader(stream))
            self.assertEqual(len(rows_a), 16)
            self.assertEqual([int(row["slot"]) for row in rows_b], list(range(1, 17)))
            for a, b in zip(rows_a, rows_b, strict=True):
                self.assertGreaterEqual(int(b["latency_ns"]), 0)
                self.assertEqual(b["mode"], "fixed_work")
                self.assertEqual(b["fallback"], "0")
                self.assertEqual({k: v for k, v in a.items() if k != "latency_ns"},
                                 {k: v for k, v in b.items() if k != "latency_ns"})
                self.assertEqual(len(b["rank_scores_sha256"]), 64)

    def test_resume_rejects_weather_and_policy_identity_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            ident = identity("eaceg")
            self.run_short(run, "smoke", ident, NativePolicy("eaceg"), self.tape, max_new_steps=3)
            changed_tape = self.tape.copy()
            changed_tape[-1] = 1 - changed_tape[-1]
            with self.assertRaisesRegex(ValueError, "identical environment tape"):
                self.run_short(run, "smoke", ident, NativePolicy("eaceg"), changed_tape)
            with self.assertRaisesRegex(ValueError, "Immutable receipt differs"):
                self.run_short(run, "smoke", dict(ident, rep_id="different-policy"), NativePolicy("eaceg"), self.tape)
            with self.assertRaisesRegex(ValueError, "deployment identity differs"):
                self.run_short(run, "smoke", ident, NativePolicy("ltr_v1"), self.tape)

    def test_completed_mission_checks_artifact_hash_on_resume(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            ident = identity("eaceg")
            receipt = self.run_short(run, "smoke", ident, NativePolicy("eaceg"), self.tape)
            trajectory = run / receipt["row"]["trajectory_path"]
            with trajectory.open("ab") as stream:
                stream.write(b"unit-tamper")
            with self.assertRaisesRegex(ValueError, "artifact changed"):
                self.run_short(run, "smoke", ident, NativePolicy("eaceg"), self.tape)

    def test_export_requires_verified_artifacts_and_keeps_slot_accounting(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            receipt = self.run_short(run, "smoke", identity("eaceg"), NativePolicy("eaceg"), self.tape)
            self.assertEqual(export_split(run, "smoke"), 1)
            with (run / "smoke_missions.csv").open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["status"], "ok")
            with gzip.open(run / "smoke_decisions.csv.gz", "rt", encoding="utf-8", newline="") as stream:
                decisions = list(csv.DictReader(stream))
            self.assertEqual(len(decisions), int(float(rows[0]["duration_s"])))
            self.assertEqual({row["protocol_id"] for row in decisions}, {receipt["identity"]["protocol_id"]})
            path = run / receipt["row"]["trajectory_path"]
            with path.open("ab") as stream:
                stream.write(b"unit-tamper")
            with self.assertRaises(ValueError):
                export_split(run, "smoke")

    def test_all_eleven_policies_cannot_observe_changed_future_tail(self):
        # New neural scorers are seeded, untrained test fixtures. This tests the
        # causal deployment interfaces, not training quality or a scientific fit.
        import torch
        from hap_benchmark.neural import Learner, sample_from_batch
        from hap_benchmark.ranknet import Normalizer, RankNet, RankNetModel, RankNetPolicy
        from hap_benchmark.search import SearchPolicy
        changed = self.tape.copy()
        changed[1:] = 1 - changed[1:]
        first = self.diagnostic_environment(self.tape).observation()
        second = self.diagnostic_environment(changed).observation()

        def neural(method):
            learner = Learner(method, STATE_DIM, seed=15)
            class TestAdapter:
                def act(self, obs):
                    batch = candidate_batch(obs)
                    action, _, _ = learner.act(sample_from_batch(batch), np.random.default_rng(61), explore=False)
                    return dict(batch.record, selected=action)
            return TestAdapter()

        torch.manual_seed(53)
        scorer = RankNetModel(RankNet(), Normalizer.fit(np.zeros((2, 32), np.float32)), {"seed": 53})
        factories = {"ltr_v1": lambda: NativePolicy("ltr_v1"), "eaceg": lambda: NativePolicy("eaceg"),
                     "ranknet": lambda: RankNetPolicy(scorer, threshold=0),
                     "beam": lambda: SearchPolicy("beam", {"horizon": 1, "width": 2}, rng_seed=70, ubar=.7, ebar=130),
                     "mcts": lambda: SearchPolicy("mcts", {"horizon": 3, "simulations": 16}, rng_seed=70, ubar=.7, ebar=130),
                     "cem": lambda: SearchPolicy("cem", {"horizon": 3, "population": 8, "iters": 2}, rng_seed=70, ubar=.7, ebar=130)}
        factories.update({m: (lambda method=m: neural(method)) for m in ("a2c", "dqn", "ppo", "d3qn", "sac")})
        self.assertEqual(len(factories), 11)
        for method, factory in factories.items():
            with self.subTest(method=method):
                a, b = factory().act(first), factory().act(second)
                self.assertEqual(a["selected"], b["selected"])
                j = int(a["selected"])
                np.testing.assert_array_equal(a["q"][j], b["q"][j])
                np.testing.assert_array_equal(a["feasible"], b["feasible"])


if __name__ == "__main__":
    unittest.main()
