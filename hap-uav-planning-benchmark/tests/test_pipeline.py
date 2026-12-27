"""Protocol orchestration tests using synthetic in-memory/unit-only artifacts.

No weather is generated and no model is trained here. The tiny mocked mission
records exist solely in temporary directories to test identities and selection.
They never enter the experiment runner or reported scientific tables.
"""
from __future__ import annotations

from contextlib import ExitStack, contextmanager
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from hap_benchmark import pipeline
from hap_benchmark.io import atomic_json, digest, sha


def unit_manifest(count=64):
    rows = [dict(index=i + 1, weather_root=f"unit-train-root-{i + 1:02d}", weather_seed=i + 1)
            for i in range(count)]
    return dict(roles={"train": rows, "dev": [dict(index=1, weather_root="unit-dev-root", weather_seed=999)]})


@contextmanager
def unit_development_harness(run):
    """Real identity/cache code around deliberately mocked, cheap producers."""
    entries = [dict(index=i + 1, weather_root=f"unit-dev-root-{i + 1}") for i in range(8)]
    calls = []

    class UnitPool:
        def __init__(self, directory, role):
            self.entries = entries

        def scenario(self, entry, coverage):
            return ("unit tape", entry["index"], coverage), {"unit_fixture": True}

    def unit_identity(run, role, entry, coverage, method, config, rep, rep_id, *, trial_id="main", protocol_id=None):
        identity = dict(env_index=entry["index"], weather_root=entry["weather_root"], coverage_pct=coverage,
                        scenario_id=f"unit-{entry['index']}-{coverage}", method=method, rep=rep,
                        config_id=digest(config), rep_id=rep_id, trial_id=trial_id,
                        protocol_id="unit-fixture-not-results")
        identity["cell_id"] = digest(identity)[:24]
        return identity

    def unit_mission(directory, split, identity, policy, tape):
        calls.append(dict(identity))
        folder = Path(directory) / "unit_missions" / identity["cell_id"]
        folder.mkdir(parents=True)
        np.savez(folder / "trajectory.npz", latency_ns=np.array([1_000_000, 1_500_000], dtype=np.int64))
        row = dict(identity, status="ok", key_gbit=1.0, trajectory_path=str((folder / "trajectory.npz").relative_to(directory)))
        atomic_json(folder / "identity.json", identity, immutable=True)
        receipt = dict(status="ok", identity=identity, row=row,
                       artifacts={name: sha(folder / name) for name in ("trajectory.npz", "identity.json")})
        atomic_json(folder / "receipt.json", receipt, immutable=True)
        return receipt

    with ExitStack() as stack:
        stack.enter_context(patch.object(pipeline, "ScenarioPool", UnitPool))
        stack.enter_context(patch.object(pipeline, "_identity", side_effect=unit_identity))
        stack.enter_context(patch.object(pipeline, "run_mission", side_effect=unit_mission))
        stack.enter_context(patch.object(pipeline, "make_policy", return_value="unit policy"))
        stack.enter_context(patch.object(pipeline, "export_split", return_value=32))
        stack.enter_context(patch.object(pipeline, "heartbeat"))
        stack.enter_context(patch("hap_benchmark.environment.Environment", return_value=SimpleNamespace(observation=lambda: "unit observation")))
        profiler = stack.enter_context(patch("hap_benchmark.runtime.profile_policy"))
        yield calls, profiler


class PipelineTests(unittest.TestCase):
    def test_single_stream_uses_all_64_roots_four_levels_before_recycling(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            atomic_json(run / "seed_manifest.json", unit_manifest())
            pool = pipeline.ScenarioPool(run)
            pool.scenario = lambda entry, coverage: ((entry["index"], coverage), {})
            with patch.object(pipeline.ScenarioPool, "scenario_id", side_effect=lambda e, c: f"unit-{e['index']}-{c}"):
                cases = [pool(episode, 0)["tape"] for episode in range(256)]
                self.assertEqual(len(set(cases)), 256)
                self.assertEqual(cases[:8], [(1, 20), (1, 40), (1, 60), (1, 80),
                                            (2, 20), (2, 40), (2, 60), (2, 80)])
                self.assertEqual(pool(256, 0)["tape"], cases[0])

    def test_a2c_four_streams_balance_levels_and_use_all_roots(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            atomic_json(run / "seed_manifest.json", unit_manifest())
            pool = pipeline.ScenarioPool(run)
            pool.streams = 4
            pool.scenario = lambda entry, coverage: ((entry["index"], coverage), {})
            with patch.object(pipeline.ScenarioPool, "scenario_id", side_effect=lambda e, c: f"unit-{e['index']}-{c}"):
                cases = [pool(episode, stream)["tape"] for episode in range(64) for stream in range(4)]
                self.assertEqual(len(set(cases)), 256)
                self.assertEqual([pool(0, s)["tape"] for s in range(4)], [(1, 20), (1, 40), (1, 60), (1, 80)])
                self.assertEqual(pool(64, 0)["tape"], (1, 20))

    def test_provider_identity_binds_scheduling_source_and_coverage_order(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            atomic_json(run / "seed_manifest.json", unit_manifest())
            first = pipeline.ScenarioPool(run).manifest_hash
            self.assertEqual(first, pipeline.ScenarioPool(run).manifest_hash)
            with patch.object(pipeline.inspect, "getsource", return_value="unit changed scheduling source"):
                self.assertNotEqual(first, pipeline.ScenarioPool(run).manifest_hash)
            with patch.object(pipeline, "COVERAGES", (80, 60, 40, 20)):
                self.assertNotEqual(first, pipeline.ScenarioPool(run).manifest_hash)
            self.assertNotEqual(first, pipeline.ScenarioPool(run, "dev").manifest_hash)

    def test_ranknet_replica_and_common_config_identifiers_are_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            model = run / "unit-model.pt"
            model.write_bytes(b"unit model bytes, never loaded")
            common = dict(target_override_fraction=.5, gate="unit gate rule", architecture="64-32-1")
            deployed = dict(common, threshold=.125)
            stats = dict(ubar=.5, ebar=140.0, alpha=1.0)
            with unit_development_harness(run) as (calls, profiler):
                result = pipeline.development_panel(run, "ranknet", deployed, [model], "gate2_rep3", stats,
                                                     rep_numbers=[3], identity_config=common)
                self.assertEqual(len(calls), 32)
                self.assertEqual({row["rep"] for row in result["rows"]}, {3})
                self.assertEqual({row["config_id"] for row in result["rows"]}, {digest(common)})
                self.assertEqual(result["config_id"], digest(common))
                expected_rep = digest(dict(model_sha256=sha(model), threshold=.125))
                self.assertEqual({row["rep_id"] for row in result["rows"]}, {expected_rep})
                profiler.assert_called_once()
                self.assertEqual(profiler.call_args.kwargs["warmup"], 100)
                self.assertEqual(profiler.call_args.kwargs["replay_passes"], 3)
                cached = pipeline.development_panel(run, "ranknet", deployed, [model], "gate2_rep3", stats,
                                                     rep_numbers=[3], identity_config=common)
                self.assertEqual(cached, result)
                self.assertEqual(len(calls), 32)
                self.assertEqual(profiler.call_count, 1)

    def test_development_cache_rejects_changed_rep_gate_stats_or_model(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            model = run / "unit-model.pt"
            model.write_bytes(b"unit model bytes, never loaded")
            common = dict(target_override_fraction=.5, gate="unit rule")
            deployed = dict(common, threshold=.125)
            stats = dict(ubar=.5, ebar=140.0, alpha=1.0)
            with unit_development_harness(run):
                pipeline.development_panel(run, "ranknet", deployed, [model], "gate2_rep3", stats,
                                           rep_numbers=[3], identity_config=common)
                for changed in (
                    dict(rep_numbers=[2], identity_config=common, config=deployed, stats=stats),
                    dict(rep_numbers=[3], identity_config=dict(common, gate="changed rule"), config=deployed, stats=stats),
                    dict(rep_numbers=[3], identity_config=common, config=dict(deployed, threshold=.25), stats=stats),
                    dict(rep_numbers=[3], identity_config=common, config=deployed, stats=dict(stats, ubar=.6)),
                ):
                    with self.subTest(changed=changed), self.assertRaisesRegex(ValueError, "trial identity changed"):
                        pipeline.development_panel(run, "ranknet", changed["config"], [model], "gate2_rep3", changed["stats"],
                                                   rep_numbers=changed["rep_numbers"], identity_config=changed["identity_config"])
                model.write_bytes(b"unit changed model bytes, never loaded")
                with self.assertRaisesRegex(ValueError, "trial identity changed"):
                    pipeline.development_panel(run, "ranknet", deployed, [model], "gate2_rep3", stats,
                                               rep_numbers=[3], identity_config=common)

    def test_development_cache_rechecks_real_artifact_hashes(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            model = run / "unit-model.pt"
            model.write_bytes(b"unit model bytes, never loaded")
            config = dict(threshold=.25)
            stats = dict(ubar=.5, ebar=140.0, alpha=1.0)
            with unit_development_harness(run):
                result = pipeline.development_panel(run, "ranknet", config, [model], "unit-trial", stats, rep_numbers=[3])
                path = run / result["rows"][0]["trajectory_path"]
                with path.open("ab") as stream:
                    stream.write(b"unit corrupt artifact")
                with self.assertRaisesRegex(ValueError, "Development artifact changed"):
                    pipeline.development_panel(run, "ranknet", config, [model], "unit-trial", stats, rep_numbers=[3])

    def test_selection_obeys_preregistered_cost_yield_and_incomplete_rules(self):
        def trial(name, mean, latency, status="complete"):
            return dict(config_id=name, mean_gbit=mean, pooled_p99_ms=latency, status=status)
        fast = trial("fast", 1, 1000)
        late = trial("late", 100, 1000.001)
        self.assertEqual(pipeline.choose_trial([fast, late]), fast)
        higher = trial("higher", 2, 1000)
        self.assertEqual(pipeline.choose_trial([higher, fast]), higher)
        tie_fast = trial("tie_fast", 2, 50)
        self.assertEqual(pipeline.choose_trial([higher, tie_fast]), tie_fast)
        self.assertEqual(pipeline.choose_trial([trial("late-high", 100, 1500), trial("late-fast", 1, 1100)])["config_id"], "late-fast")
        with self.assertRaisesRegex(ValueError, "must finish"):
            pipeline.choose_trial([fast, trial("incomplete", 0, None, status="partial")])


if __name__ == "__main__":
    unittest.main()
