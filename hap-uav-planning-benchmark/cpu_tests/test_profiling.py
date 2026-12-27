"""Synthetic CPU profiler contracts; no experiment or trained policy is run."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from hap_uav_cvqkd.resources import config
from hap_benchmark.environment import candidate_record
from cpu_benchmark import profiling as p


class _FixturePolicy:
    def act(self, obs):
        record = candidate_record(obs)
        record["selected"] = int(np.flatnonzero(record["feasible"])[0])
        return record


class CpuProfilingTests(unittest.TestCase):
    def make_case(self, root, env=1, coverage=20):
        cfg = config()
        K = 40
        folder = root / f"fixture{env}_p{coverage}"
        folder.mkdir()
        tape = folder / "tape.npy"
        np.save(tape, np.zeros((K + 1, 50, 50), np.uint8), allow_pickle=False)
        q = np.tile(np.asarray(cfg.initial_xy), (K + 1, 1))
        remaining = np.linspace(cfg.energy_j, 0, K + 1)
        dense = np.zeros(K, np.int8)
        dense[13] = 1  # Rare-generator metadata fixture, not actual weather.
        trajectory = folder / "trajectory.npz"
        np.savez(trajectory, q=q, remaining=remaining, actual=np.zeros(K + 1, np.uint8), dense=dense)
        return dict(env_index=env, coverage_pct=coverage, tape_path=str(tape), trajectory_path=str(trajectory),
                    trajectory_sha256=p.sha(trajectory), tape_sha256=p.sha(tape),
                    rng_seeds={method: 100 + index for index, method in enumerate(p._methods())})

    def test_selection_is_deterministic_battery_stratified_and_keeps_rare_branch(self):
        remaining = np.linspace(100, 0, 41)
        dense = np.zeros(40, bool); dense[13] = True
        slots = p._select_slots(remaining, dense, 100)
        self.assertEqual(slots, p._select_slots(remaining.copy(), dense.copy(), 100))
        self.assertEqual(len(slots), 12)
        self.assertIn(13, slots)
        bands = {min(3, int(4 * remaining[slot] / 100)) for slot in slots}
        self.assertEqual(bands, {0, 1, 2, 3})

    def test_native_state_reconstruction_contains_only_observed_history(self):
        with tempfile.TemporaryDirectory() as folder:
            case = self.make_case(Path(folder))
            states = p._case_states(case)
            self.assertEqual(len(states), 12)
            for descriptor, obs in states:
                self.assertEqual(obs.slot, descriptor["slot"])
                self.assertEqual(obs.past_clear_slots, obs.slot)
                self.assertFalse(hasattr(obs, "tape"))
                self.assertFalse(hasattr(obs, "weather_root"))
                with self.assertRaises(ValueError): obs.current.mask[0, 0] = 1

    def test_quantiles_pool_raw_samples_and_use_strict_one_second_miss(self):
        values = [1_000_000, 1_000_000_000, 1_000_000_001]
        result = p._summarize([dict(latency_ns=value) for value in values])
        self.assertEqual(result["sample_count"], 3)
        self.assertEqual(result["miss_1s_count"], 1)
        self.assertEqual(result["miss_1s"], 1 / 3)
        self.assertEqual(result["p99_ms"], float(np.quantile(values, .99)) / 1e6)

    def test_two_case_profile_warms_once_uses_paired_states_and_independent_rng(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            cases = [self.make_case(root), self.make_case(root, env=2, coverage=40)]
            seeds = []
            def factory(method, seed, stats):
                seeds.append(seed)
                return _FixturePolicy()
            with patch.object(p, "_make", side_effect=factory):
                rows = p._profile_method(root, "eaceg", cases, dict(ubar=.5, ebar=140), "synthetic-fixture")
            self.assertEqual(len(rows), 2)
            self.assertEqual(len(seeds), 1 + 100 + 2 * 36)
            all_sample_seeds = []
            import csv
            for row in rows:
                self.assertEqual(row["sample_count"], 36)
                self.assertEqual(row["state_count"], 12)
                self.assertEqual(row["warmup_calls_per_method"], 100)
                self.assertFalse(row["independent_performance_samples"])
                with Path(row["raw_path"]).open(newline="", encoding="utf-8") as source:
                    raw = list(csv.DictReader(source))
                self.assertEqual({int(item["replay_pass"]) for item in raw}, {1, 2, 3})
                all_sample_seeds.extend(int(item["rng_seed"]) for item in raw)
            self.assertEqual(len(all_sample_seeds), len(set(all_sample_seeds)))
            with patch.object(p, "_make", side_effect=AssertionError("Resume must not rerun timing")):
                resumed = p._profile_method(root, "eaceg", cases, dict(ubar=.5, ebar=140), "synthetic-fixture")
            self.assertEqual(rows, resumed)
            path = Path(rows[0]["raw_path"])
            path.write_text(path.read_text(encoding="utf-8") + "tampered\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "raw artifact"):
                p._profile_method(root, "eaceg", cases, dict(ubar=.5, ebar=140), "synthetic-fixture")

    def test_partial_panels_and_different_weather_cannot_be_paired(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            first = self.make_case(root)
            second = self.make_case(root, env=2, coverage=40)
            rows = [dict(env_index=1, coverage_pct=20, method=method, rng_seed=11 + index,
                         tape_path=first["tape_path"], trajectory_path=first["trajectory_path"], status="ok")
                    for index, method in enumerate(p._methods())]
            with self.assertRaisesRegex(ValueError, "No complete paired"):
                p._cases(root, rows[:1])
            rows[-1]["tape_path"] = second["tape_path"]
            with self.assertRaisesRegex(ValueError, "same profiling weather"):
                p._cases(root, rows)


if __name__ == "__main__":
    unittest.main()
