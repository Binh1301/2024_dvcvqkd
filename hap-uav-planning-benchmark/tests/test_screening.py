"""Synthetic/local diagnostic contracts, never benchmark observations."""
from pathlib import Path
from dataclasses import replace
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from hap_uav_cvqkd.resources import config
from hap_benchmark.environment import Environment as NativeEnvironment, candidate_record
from hap_benchmark.io import atomic_json, read, sha
from hap_benchmark.policies import NativePolicy
from hap_benchmark import screening as s


class ScreeningTests(unittest.TestCase):
    def test_latency_quartiles_without_labels_are_fixed(self):
        rows = [dict(method=method, status="ok", config_id=f"{method}_{i:02d}",
                     p99_ms=float(i), config={"horizon": i+1})
                for method in s.METHODS for i in range(9)]
        selected = s.select_configs(rows)
        for method in s.METHODS:
            self.assertEqual([x["horizon"] for x in selected[method]], [2, 4, 6, 8])
        self.assertEqual(selected, s.select_configs(list(reversed(rows))))

    def test_labelled_quartile_selection_and_missing_label_fail_closed(self):
        rows = [dict(method="beam", status="ok", config_id=f"c{i}", p99_ms=i,
                     config={"width": i+1}) for i in range(8)]
        labels = {r["config_id"]: 8-r["p99_ms"] for r in rows}
        selected = s.select_configs(rows, labels)
        self.assertEqual([x["width"] for x in selected["beam"]], [2, 4, 6, 8])
        del labels["c0"]
        with self.assertRaises(ValueError):
            s.select_configs(rows, labels)

    def test_within_state_statistics_and_ties(self):
        positive = s.proxy_metrics([0, 1, 2], [2, 3, 4], [0, 2])
        self.assertEqual(positive["spearman_within_state"], 1.0)
        self.assertEqual(positive["selected_subset_regret_gbit"], [2, 0])
        self.assertTrue(positive["top1_in_best_tie_group"])
        negative = s.proxy_metrics([3, 2, 1], [2, 3, 4])
        self.assertEqual(negative["spearman_within_state"], -1.0)
        self.assertEqual(negative["top1_subset_regret_gbit"], 2)
        tied = s.proxy_metrics([0, 1, 2], [0, 0, 0])
        self.assertTrue(tied["all_key_labels_tied"])
        self.assertIsNone(tied["spearman_within_state"])
        self.assertEqual(tied["top1_subset_regret_gbit"], 0)
        with self.assertRaises(ValueError):
            s.proxy_metrics([1, float("nan")], [1, 2])

    @staticmethod
    def make_corpus_fixture(run):
        cfg = config()
        tape = np.zeros((13, 50, 50), dtype=np.uint8)
        rows = []
        for coverage in s.COVERAGES:
            for root in ("unit_root0", "unit_root1"):
                folder = run / root / str(coverage)
                folder.mkdir(parents=True)
                q = np.tile(np.asarray(cfg.initial_xy), (13, 1))
                remaining = np.linspace(cfg.energy_j, 0, 13)
                trajectory = folder / "trajectory.npz"
                np.savez_compressed(trajectory, q=q, remaining=remaining,
                    energy=np.r_[0., np.full(12, cfg.energy_j/12)], actual=np.zeros(13, np.uint8),
                    headings=np.zeros(13), selected=np.zeros(12, int), dense=np.r_[np.zeros(6), np.ones(6)])
                rows.append(dict(method="eaceg", status="ok", coverage_pct=coverage,
                                 weather_root=root, scenario_id=f"{root}_{coverage}",
                                 trajectory_path=str(trajectory.relative_to(run))))
        return tape, rows

    def test_corpus_stratified_deterministic_and_traceable(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            tape, rows = self.make_corpus_fixture(run)
            with patch.object(s, "_weather_path", return_value=Path("dummy")), patch.object(s, "load_tape", return_value=tape):
                states = s.build_state_corpus(run, rows, 16)
                again = s.build_state_corpus(run, list(reversed(rows)), 16)
            self.assertEqual(states, again)
            self.assertEqual(len({x["state_id"] for x in states}), len(states))
            self.assertLessEqual(len(states), 16)
            self.assertEqual({x["coverage_pct"] for x in states}, set(s.COVERAGES))
            self.assertEqual({x["battery_stage"] for x in states}, {0, 1, 2})
            self.assertEqual({x["weather_root"] for x in states}, {"unit_root0", "unit_root1"})
            self.assertTrue(all(x["current_mask_sha256"] for x in states))
            self.assertTrue(all(0 <= x["slot"] < 12 for x in states))
            with self.assertRaises(ValueError):
                s._inside(run, "../outside")

    def test_screen_resumes_without_retiming_completed_calls(self):
        class FakePolicy:
            calls = 0
            def __init__(self, *args, **kwargs):
                pass
            def act(self, obs):
                type(self).calls += 1
                record = candidate_record(obs)
                action = int(np.flatnonzero(record["feasible"])[0])
                return dict(record, selected=action, search_metadata=dict(candidate_calls=1,
                    branches_generated=int(record["feasible"].sum())))
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            tape, rows = self.make_corpus_fixture(run)
            with (patch.object(s, "_weather_path", return_value=Path("dummy")),
                  patch.object(s, "load_tape", return_value=tape),
                  patch.object(s, "SearchPolicy", FakePolicy),
                  patch.object(s, "config_grid", return_value=[{"horizon": 1}])):
                first = s.screen(run, rows, {"ubar": .5, "ebar": 130.}, max_states=4)
                calls = FakePolicy.calls
                second = s.screen(run, rows, {"ubar": .5, "ebar": 130.}, max_states=4)
            self.assertEqual(calls, 12)
            self.assertEqual(FakePolicy.calls, calls)
            self.assertEqual(first, second)
            self.assertTrue(first["coverage_complete"])
            self.assertFalse(first["final_config_selection_complete"])
            self.assertTrue((run / s.SCREEN_DIR / "summary.csv").exists())

    def test_all_40_real_grid_configs_respect_last_physical_slot(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            _, prefix, state = self.prefix_fixture(run)
            obs = replace(prefix.observation(), slot=2999)
            state["slot"] = 2999
            state["dense"] = False
            with (patch.object(s, "build_state_corpus", return_value=[state]),
                  patch.object(s, "state_observation", return_value=obs)):
                receipt = s.screen(run, [], {"ubar": .5, "ebar": 130.}, max_states=1)
            self.assertEqual(receipt["calls"], 40)
            self.assertEqual(len(receipt["summaries"]), 40)
            self.assertTrue(all(0 < len(configs) <= 4 for configs in receipt["selected"].values()))
            self.assertFalse(receipt["coverage_complete"])
            for path in (run / s.SCREEN_DIR / "calls").glob("*.json"):
                self.assertEqual(read(path)["status"], "ok")

    @staticmethod
    def prefix_fixture(run):
        # Four-slot diagnostics preserve native physics. These values are unit
        # fixtures and never appear in runs/<run_id> scientific tables.
        tape = np.zeros((5, 50, 50), dtype=np.uint8)
        env = NativeEnvironment(tape, max_steps=4)
        baseline = NativePolicy("eaceg")
        for _ in range(2):
            r = baseline.act(env.observation())
            env.step(r, r["selected"])
        path = run / "prefix.npz"
        np.savez_compressed(path, **env.arrays())
        obs = env.observation()
        state = dict(state_id="synthetic_unit_state", weather_root="synthetic_unit_root", coverage_pct=40,
            scenario_id="synthetic_unit_scenario", trajectory_path=path.name,
            trajectory_sha256=sha(path), slot=env.slot, q=obs.q.tolist(), remaining_j=obs.remaining_j,
            heading_rad=obs.heading_rad, past_clear_slots=obs.past_clear_slots)
        return tape, env, state

    def test_forced_action_retains_full_prefix_and_resumes_interruption(self):
        class InterruptedPolicy:
            def __init__(self, *args):
                pass
            def act(self, obs):
                raise RuntimeError("Synthetic infrastructure interruption")
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            tape, prefix, state = self.prefix_fixture(run)
            record = candidate_record(prefix.observation())
            action = int(np.flatnonzero(record["feasible"])[0])
            identity = {"unit": True, "action": action}
            folder = run / "label"
            with patch.object(s, "Environment", side_effect=lambda x: NativeEnvironment(x, max_steps=4)):
                with patch.object(s, "NativePolicy", InterruptedPolicy):
                    with self.assertRaisesRegex(RuntimeError, "Synthetic"):
                        s._label_action(run, state, tape, record, action, folder, identity)
                self.assertTrue((folder / "checkpoint.pkl").exists())
                result = s._label_action(run, state, tape, record, action, folder, identity)
                resumed = s._label_action(run, state, tape, record, action, folder, identity)
            self.assertEqual(result, resumed)
            self.assertEqual(result["final_slots"], 4)
            with np.load(folder / "trajectory.npz") as branch:
                np.testing.assert_array_equal(branch["q"][:3], np.asarray(prefix.qpath))
                self.assertEqual(int(branch["selected"][2]), action)

    def test_proxy_union_labels_each_distinct_action_once_and_resumes(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            tape, prefix, state = self.prefix_fixture(run)
            with patch.object(s, "Environment", side_effect=lambda x: NativeEnvironment(x, max_steps=4)):
                first = s.evaluate_proxy(run, [state], lambda _: tape,
                    {"beam": [{"horizon": 1, "width": 2}]}, {"ubar": .5, "ebar": 130.})
                second = s.evaluate_proxy(run, [state], lambda _: tape,
                    {"beam": [{"horizon": 1, "width": 2}]}, {"ubar": .5, "ebar": 130.})
            self.assertEqual(first, second)
            result = read(run / s.PROXY_DIR / "states" / (state["state_id"] + ".json"))
            self.assertEqual(len(result["actions"]), len(set(result["actions"])))
            self.assertEqual(len(result["random_actions"]), 8)
            self.assertIn(result["baseline_action"], result["actions"])
            self.assertEqual(first["labeled_distinct_first_actions"], len(result["actions"]))
            self.assertFalse(first["used_for_training"])

    def test_quality_variant_requires_predeclared_train_normalization(self):
        with tempfile.TemporaryDirectory() as tmp:
            for variant in ({}, {"name": "normalized_mean_transmittance", "train_reference": .5},
                            {"name": "normalized_mean_transmittance", "train_reference": 0, "predeclared": True}):
                with self.assertRaises(ValueError):
                    s.evaluate_proxy(tmp, [{"state_id": "fixture"}], None, {}, {"ubar": .5, "ebar": 130},
                                     quality_variant=variant)


if __name__ == "__main__":
    unittest.main()
