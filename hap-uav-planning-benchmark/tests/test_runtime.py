"""Timing/IPC contract fixtures. These controlled sleeps are not research results."""
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

import numpy as np

from hap_benchmark.environment import Environment, candidate_record
from hap_benchmark.runtime import (
    DeadlineController, profile_policy, profile_spec, run_deadline_mission,
    summarize_latency, validate_record, profile_selected, run_deadline_selected,
)


class ControlledPolicy:
    def __init__(self, spec):
        self.delay = float(spec.get("delay_s", 0))
        self.calls = 0

    def act(self, obs, rng=None):
        self.calls += 1
        time.sleep(self.delay)
        record = candidate_record(obs)
        ids = np.flatnonzero(record["feasible"])
        record["selected"] = None if not len(ids) else int(ids[-1])
        return record

    def state_dict(self):
        return dict(calls=self.calls)

    def load_state_dict(self, state):
        self.calls = state["calls"]


def make_controlled_policy(spec):
    """Importable top-level spawn fixture, never configured by study runners."""
    return ControlledPolicy(spec)


def controlled_spec(delay_s=0):
    return dict(factory="test_runtime:make_controlled_policy", delay_s=delay_s, rng_seed=941)


class RuntimeTests(unittest.TestCase):
    def observation(self):
        return Environment(np.zeros((3, 50, 50), np.uint8), max_steps=2).observation()

    def test_pooled_quantiles_and_strict_miss_boundaries(self):
        rows = [dict(latency_ns=n) for n in (10_000_000, 10_000_001, 1_000_000_000, 1_000_000_001)]
        result = summarize_latency(rows)
        self.assertEqual(result["calls"], 4)
        self.assertEqual(result["misses_10ms"], 3)
        self.assertEqual(result["misses_1000ms"], 1)
        self.assertEqual(result["miss_rate_1000ms"], .25)
        self.assertEqual(result["p99_ms"], float(np.quantile([r["latency_ns"] for r in rows], .99)) / 1e6)

    def test_final_action_validation_charges_physical_checks(self):
        obs = self.observation()
        record = ControlledPolicy({}).act(obs)
        self.assertEqual(validate_record(obs, record), record["selected"])
        j = record["selected"]
        record["E"][j] += 1
        with self.assertRaises(ValueError): validate_record(obs, record)
        record = ControlledPolicy({}).act(obs)
        record["q"][record["selected"]] = [-1, 20]
        with self.assertRaises(ValueError): validate_record(obs, record)

    def test_serial_profile_warms_resets_three_passes_and_records_raw_calls(self):
        obs = self.observation()
        policy = ControlledPolicy({})
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "profile"
            result = profile_policy(policy, [obs, obs], target, warmup=100, replay_passes=3)
            self.assertEqual(len(result["rows"]), 6)
            self.assertEqual(result["summary"]["calls"], 6)
            self.assertEqual(result["warmup_calls"], 100)
            self.assertEqual(policy.state_dict(), dict(calls=0))
            self.assertTrue((target / "raw_latency.csv").exists())
            self.assertTrue((target / "receipt.json").exists())
            self.assertFalse(result["independent_performance_samples"])
            with self.assertRaises(FileExistsError): profile_policy(policy, [obs], target)
        with self.assertRaises(ValueError): profile_policy(policy, [obs], warmup=99)
        with self.assertRaises(ValueError): profile_policy(policy, [obs], replay_passes=2)

    def test_fresh_spawn_profile_reports_cold_load_and_three_raw_calls(self):
        with tempfile.TemporaryDirectory() as folder:
            report = profile_spec(controlled_spec(), [self.observation()], Path(folder) / "fresh", timeout_s=60)
            self.assertEqual(report["summary"]["calls"], 3)
            self.assertGreaterEqual(report["cold_start_ns"], 0)
            self.assertEqual(report["status"], "CURRENTLY_VERIFIED_PASS")

    def test_resident_worker_returns_fast_policy_action_within_actual_deadline(self):
        obs = self.observation()
        expected = ControlledPolicy({}).act(obs)["selected"]
        with DeadlineController(controlled_spec(), reserve_ms=30) as controller:
            began = time.perf_counter_ns()
            result = controller.decide(obs, 500)
            actual_elapsed = time.perf_counter_ns() - began
            self.assertIsNotNone(result.record)
            self.assertFalse(result.fallback)
            self.assertEqual(result.record["native_action_id"], expected)
            self.assertLess(actual_elapsed, result.budget_ns)
            validate_record(obs, result.record)

    def test_late_worker_action_is_discarded_and_timely_fallback_is_used(self):
        obs = self.observation()
        late_choice = ControlledPolicy({}).act(obs)["selected"]
        with DeadlineController(controlled_spec(.5), reserve_ms=60) as controller:
            began = time.perf_counter_ns()
            result = controller.decide(obs, 200)
            actual_elapsed = time.perf_counter_ns() - began
            self.assertIsNotNone(result.record)
            self.assertTrue(result.fallback)
            self.assertEqual(result.status, "fallback")
            self.assertLess(actual_elapsed, result.budget_ns)
            self.assertNotEqual(result.record["native_action_id"], late_choice)
            settled = controller.settle_between_slots(.8)
            self.assertEqual(settled["late_results_discarded"], 1)
            self.assertFalse(settled["busy"])

    def test_late_fallback_never_invents_a_valid_response(self):
        obs = self.observation()
        native = candidate_record
        def deliberately_slow_fallback(observation):
            time.sleep(.02)
            return native(observation)
        with DeadlineController(controlled_spec()) as controller:
            with patch("hap_benchmark.runtime.candidate_record", deliberately_slow_fallback):
                answer = controller.decide(obs, 1)
            self.assertIsNone(answer.record)
            self.assertEqual(answer.status, "no_valid_response")
            self.assertFalse(answer.dispatched)
            self.assertGreater(answer.latency_ns, answer.budget_ns)

    def test_deadline_closed_loop_is_separate_complete_diagnostic_data(self):
        tape = np.zeros((4, 50, 50), np.uint8)
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "deadline"
            receipt = run_deadline_mission(output, dict(split="smoke", method="controlled"), controlled_spec(), tape, 500, max_steps=3)
            self.assertEqual(receipt["status"], "ok")
            self.assertTrue(receipt["mission_complete"])
            self.assertEqual(receipt["completed_slots"], 3)
            self.assertTrue(receipt["diagnostic_horizon"])
            self.assertEqual(receipt["decision_summary"]["calls"], 3)
            self.assertFalse(receipt["hard_real_time_established"])
            self.assertTrue((output / "trajectory.npz").exists())

    def test_deadline_no_response_is_partial_not_zero_yield(self):
        tape = np.zeros((3, 50, 50), np.uint8)
        with tempfile.TemporaryDirectory() as folder:
            receipt = run_deadline_mission(Path(folder) / "none", dict(split="smoke"), controlled_spec(), tape, .000001, max_steps=2)
            self.assertEqual(receipt["status"], "deadline_no_valid_response")
            self.assertFalse(receipt["mission_complete"])
            self.assertEqual(receipt["completed_slots"], 0)
            self.assertIsNone(receipt["key_gbit"])
            self.assertIsNotNone(receipt["no_response"])
        with self.assertRaises(ValueError):
            run_deadline_mission("unused", dict(split="evaluation"), controlled_spec(), tape, 500, max_steps=2)

    def test_final_panel_profiling_refuses_incomplete_method_selection(self):
        import json
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder)
            (run / "selection.json").write_text(json.dumps(dict(ltr_v1=dict(config={}, replicates=[]))), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "complete11-method"):
                profile_selected(run)
            self.assertFalse((run / "profiling").exists())

    def test_deadline_crash_stays_failure_without_fabricating_key(self):
        tape = np.zeros((3, 50, 50), np.uint8)
        spec = dict(factory="test_runtime:missing_factory", rng_seed=1)
        with tempfile.TemporaryDirectory() as folder:
            receipt = run_deadline_mission(Path(folder) / "crash", dict(split="smoke"), spec, tape, 500, max_steps=2)
            self.assertEqual(receipt["status"], "crash")
            self.assertEqual(receipt["completed_slots"], 0)
            self.assertIsNone(receipt["key_gbit"])
            self.assertIn("missing_factory", receipt["error"])


if __name__ == "__main__":
    unittest.main()
