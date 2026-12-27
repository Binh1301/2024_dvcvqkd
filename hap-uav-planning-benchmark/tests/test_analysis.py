"""Synthetic in-memory/file fixtures test formulas; none are research results."""
from __future__ import annotations

import csv
import gzip
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from hap_benchmark.analysis import (analyze, design_modules, _metrics, _common_duration,
                                    _timings, _valid_rows, _verify_mission_rows, _verify_scientific_panel, read_trajectory)
from hap_benchmark.io import atomic_json, csv_write, digest, read, sha


def fixture_rows(complete=False):
    study, _ = design_modules()
    if complete:
        cells = list(study.matrix("extended"))
    else:
        cells = [dict(env_index=str(e), coverage_pct=str(c), method=a, rep="1")
                 for e in (1, 2) for c in study.COVER for a in ("ltr_v1", "eaceg")]
    return [dict(**x, protocol_id="SYNTHETIC_UNIT_FIXTURE", weather_root="fixture-root-" + x["env_index"],
                 scenario_id="fixture-scenario-" + x["env_index"] + "-" + x["coverage_pct"],
                 config_id="fixture-config-" + x["method"], rep_id="fixture-rep-" + x["method"] + "-" + x["rep"],
                 status="ok", key_gbit=0.0, energy_j=0.0, duration_s=0.0, clear_s=0.0, violations=0)
            for x in cells]


class AnalysisTests(unittest.TestCase):
    def test_no_data_is_not_run(self):
        with tempfile.TemporaryDirectory() as folder:
            result = analyze(folder)
            self.assertEqual(result["scope"], "NOT_RUN")
            self.assertEqual(result["expected_evaluation_missions"], 2160)
            self.assertFalse(result["confirmatory"])

    def test_partial_dev_never_gets_inference_or_imputed_cells(self):
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder)
            rows = fixture_rows()
            csv_write(run / "dev_missions.csv", rows)
            result = analyze(run)
            self.assertEqual(result["scope"], "DEV_PARTIAL_DESCRIPTIVE")
            self.assertFalse(result["confirmatory"])
            self.assertEqual(result["actual_rows"], 16)
            with (run / "analysis" / "paired.csv").open(newline="") as stream:
                self.assertEqual(list(csv.DictReader(stream)), [])
            with (run / "analysis" / "means.csv").open(newline="") as stream:
                means = list(csv.DictReader(stream))
            self.assertEqual(len(means), 10)
            self.assertTrue(all(row["ci_lo"] == "NA" for row in means))
            self.assertTrue(all(row["n_roots"] == "2" for row in means))

    def test_complete_zero_panel_requires_lock_and_has_undefined_tests(self):
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder)
            rows = fixture_rows(complete=True)
            csv_write(run / "missions.csv", rows)
            # Prefix calculations are independently checked below; this test
            # isolates panel/lifecycle/statistical behavior without physics.
            with patch("hap_benchmark.analysis._common_duration", return_value=([], [], [])), patch(
                    "hap_benchmark.analysis._verify_scientific_panel",
                    return_value=dict(status="CURRENTLY_VERIFIED_PASS", missions_verified=2160)):
                self.assertFalse(analyze(run)["confirmatory"])
                atomic_json(run / "protocol.lock.json", {"protocol_id": "SYNTHETIC_UNIT_FIXTURE"})
                result = analyze(run)
            self.assertTrue(result["confirmatory"])
            self.assertEqual(result["actual_rows"], 2160)
            with (run / "analysis" / "paired.csv").open(newline="") as stream:
                primary = [x for x in csv.DictReader(stream) if x["coverage"] == "macro" and x["reference"] == "ltr_v1"
                           and x["comparator"] in ("a2c", "dqn", "ppo", "d3qn")]
            self.assertEqual(len(primary), 4)
            self.assertTrue(all(x["p_raw"] == "undefined_zero_variance" for x in primary))
            self.assertTrue(all(x["p_holm"] == "NA" for x in primary))
            with (run / "analysis" / "sign_sensitivity.csv").open(newline="") as stream:
                signs = list(csv.DictReader(stream))
            self.assertTrue(all(x["p_sign_two_sided"] == "undefined_all_ties" for x in signs))
            with (run / "analysis" / "leave_one_checkpoint_out.csv").open(newline="") as stream:
                sensitivity = list(csv.DictReader(stream))
            self.assertTrue(sensitivity)
            self.assertTrue(all(float(x["mean_gbit"]) == 0 for x in sensitivity))

    def test_complete_csv_cannot_bypass_failed_scientific_verification(self):
        study, _ = design_modules()
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder)
            csv_write(run / "missions.csv", fixture_rows(complete=True))
            atomic_json(run / "protocol.lock.json", {"protocol_id": "SYNTHETIC_UNIT_FIXTURE"})
            with patch("hap_benchmark.analysis._common_duration", return_value=([], [], [])), patch(
                    "hap_benchmark.analysis._verify_scientific_panel", side_effect=ValueError("corrupt unit fixture artifact")), patch.object(study, "estimate") as estimate:
                result = analyze(run)
            self.assertFalse(result["confirmatory"])
            self.assertEqual(result["scientific_integrity_status"], "FAILED")
            estimate.assert_not_called()

    def test_selected_dev_panel_and_its_timings_take_precedence_over_tuning_ledger(self):
        _, timing = design_modules()
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder)
            rows = fixture_rows()
            csv_write(run / "dev_missions.csv", rows + rows)
            csv_write(run / "dev_selected_missions.csv", rows)
            with gzip.open(run / "dev_selected_decisions.csv.gz", "wt", encoding="utf-8") as stream:
                stream.write(",".join(timing.HEAD) + "\n")
            result = analyze(run)
            self.assertEqual(result["source"], "dev_selected_missions.csv")
            self.assertEqual(result["successful_valid_rows"], len(rows))
            self.assertEqual(result["timing_source"], "dev_selected_decisions.csv.gz")
            self.assertFalse(result["confirmatory"])

    def test_internal_consistency_does_not_replace_locked_schedule_identity(self):
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder)
            rows = fixture_rows()[:1]
            csv_write(run / "plan.csv", rows)
            with patch("hap_benchmark.lifecycle.verify_lock", return_value={}), patch(
                    "hap_benchmark.analysis._verify_mission_rows", return_value={}) as verify_rows:
                self.assertTrue(_verify_scientific_panel(run, rows)["locked_schedule_identity_verified"])
                verify_rows.reset_mock()
                with self.assertRaisesRegex(ValueError, "locked scenario/config/checkpoint"):
                    _verify_scientific_panel(run, [rows[0] | dict(scenario_id="other-consistent-but-wrong-scenario")])
                verify_rows.assert_not_called()

    def test_native_zero_key_mission_verification_rejects_receipt_and_payload_changes(self):
        from hap_uav_cvqkd.resources import config
        from hap_uav_cvqkd.energy import IEEE2019
        cfg = config()
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder)
            producer = dict(purpose="synthetic-unit-fixture-only")
            producer_id = digest(producer)
            atomic_json(run / "producer_registry" / (producer_id + ".json"), producer)
            # A deterministic, physically feasible all-blocked numeric fixture.
            # No weather is generated, no agent is trained, and this is never
            # emitted into an experiment run or reported as a benchmark result.
            qpath, energy, remaining = [np.asarray(cfg.initial_xy)], [0.], [cfg.energy_j]
            target_a = np.asarray(cfg.initial_xy)
            target_b = target_a + [IEEE2019.v_me * cfg.dt_s, 0.]
            for i in range(3000):
                qnext = target_b if i % 2 == 0 else target_a
                used = float(cfg.dt_s * IEEE2019.power(np.linalg.norm(qnext - qpath[-1]) / cfg.dt_s))
                if used > remaining[-1]:
                    break
                qpath.append(qnext)
                energy.append(used)
                remaining.append(remaining[-1] - used)
            slots = len(qpath) - 1
            row = fixture_rows()[0] | dict(cell_id="zero-unit-fixture", split="evaluation", duration_s=slots * cfg.dt_s,
                                         energy_j=float(np.sum(energy)))
            identity = {k: row[k] for k in ("env_index", "coverage_pct", "method", "rep", "protocol_id", "weather_root", "scenario_id", "config_id", "rep_id", "cell_id", "split")}
            target = run / "missions" / "evaluation" / row["cell_id"]
            target.mkdir(parents=True)
            atomic_json(target / "identity.json", identity)
            np.savez_compressed(target / "trajectory.npz", q=np.asarray(qpath), actual=np.ones(slots + 1, int),
                                energy=np.asarray(energy), remaining=np.asarray(remaining), selected=np.zeros(slots, int),
                                clear_total=np.zeros(slots + 1), latency_ns=np.ones(slots, int))
            with gzip.open(target / "decisions.csv.gz", "wt", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=design_modules()[1].HEAD)
                writer.writeheader()
                for i in range(slots):
                    writer.writerow({k: row[k] for k in design_modules()[1].HEAD if k in row} |
                                    dict(slot=i + 1, latency_ns=1, fallback=0, mode="fixed_work"))
            with gzip.open(run / "decisions.csv.gz", "wt", encoding="utf-8") as stream:
                with gzip.open(target / "decisions.csv.gz", "rt", encoding="utf-8") as saved:
                    stream.write(saved.read())
            artifacts = {name: sha(target / name) for name in ("identity.json", "trajectory.npz", "decisions.csv.gz")}
            atomic_json(target / "receipt.json", dict(status="ok", producer_id=producer_id, identity=identity, row=row, artifacts=artifacts))
            with patch("hap_benchmark.runner.online_producer_identity", return_value=producer):
                self.assertEqual(_verify_mission_rows(run, [row])["missions_verified"], 1)
                with self.assertRaisesRegex(ValueError, "CSV/receipt mismatch"):
                    _verify_mission_rows(run, [row | dict(clear_s=1)])
                with gzip.open(target / "decisions.csv.gz", "rt", encoding="utf-8") as stream:
                    decisions = list(csv.DictReader(stream))
                decisions[0]["latency_ns"] = "2"
                with gzip.open(run / "decisions.csv.gz", "wt", encoding="utf-8", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=design_modules()[1].HEAD)
                    writer.writeheader()
                    writer.writerows(decisions)
                with self.assertRaisesRegex(ValueError, "Aggregate timing"):
                    _verify_mission_rows(run, [row])
                with (target / "trajectory.npz").open("ab") as stream:
                    stream.write(b"changed-unit-fixture")
                with self.assertRaisesRegex(ValueError, "raw artifact"):
                    _verify_mission_rows(run, [row])

    def test_duplicate_cells_are_all_excluded_and_failure_is_not_zero_key(self):
        study, _ = design_modules()
        first = fixture_rows()[0]
        failed = dict(fixture_rows()[1], status="crash", key_gbit="")
        good, excluded = _valid_rows([first, dict(first), failed], study)
        self.assertEqual(good, [])
        self.assertEqual(len(excluded), 3)
        self.assertEqual(sum("duplicate_cell" in x["analysis_exclusion"] for x in excluded), 2)
        self.assertIn("status_crash", excluded[2]["analysis_exclusion"])

    def test_zero_duration_ratio_is_undefined_not_zero(self):
        row = _metrics([fixture_rows()[0]])[0]
        self.assertEqual(row["key_bit_per_j"], "undefined_zero_energy")
        self.assertEqual(row["key_bit_per_s"], "undefined_no_actions")
        self.assertEqual(row["experienced_blockage"], "undefined_no_actions")

    def test_pooled_p99_uses_calls_and_strict_miss_rule(self):
        _, timing = design_modules()
        rows = [dict(x, duration_s=1, energy_j=1, clear_s=0) for x in fixture_rows() if x["method"] == "ltr_v1" and x["coverage_pct"] == "20"]
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder)
            with gzip.open(run / "dev_decisions.csv.gz", "wt", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=timing.HEAD)
                writer.writeheader()
                for row, ns in zip(rows, (1_000_000, 11_000_000)):
                    writer.writerow({k: row[k] for k in timing.HEAD if k in row} | dict(slot=1, latency_ns=ns, fallback=0, mode="fixed_work"))
            stats, status = _timings(run, rows, "dev", timing)
            pooled = next(x for x in stats if x["coverage"] == "pooled")
            self.assertEqual(status["status"], "CURRENTLY_VERIFIED_PASS")
            self.assertAlmostEqual(pooled["p99_ms"], 10.9)
            self.assertAlmostEqual(pooled["mean_ms"], 6)
            self.assertEqual(pooled["miss_rate_10ms"], .5)

    def test_common_prefix_uses_native_prefix_not_full_difference(self):
        study, _ = design_modules()
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder)
            base = fixture_rows()[0]
            left = dict(base, method="ltr_v1", cell_id="v1-fixture", duration_s=2)
            right = dict(base, method="eaceg", cell_id="ea-fixture", duration_s=1)
            for row, slots in ((left, 2), (right, 1)):
                target = run / "missions" / "dev" / row["cell_id"]
                target.mkdir(parents=True)
                q = np.tile([300., 400.], (slots + 1, 1))
                np.savez_compressed(target / "trajectory.npz", q=q, actual=np.ones(slots + 1, dtype=int))
                atomic_json(target / "receipt.json", dict(status="ok", artifacts={"trajectory.npz": sha(target / "trajectory.npz")}))
            pairs, _, errors = _common_duration(run, [left, right], "dev", False, study)
            self.assertEqual(errors, [])
            self.assertEqual(len(pairs), 1)
            self.assertEqual(pairs[0]["common_slots"], 1)
            self.assertEqual(pairs[0]["delta_common_gbit"], 0)
            self.assertEqual(pairs[0]["reference_common_gbit"], 0)
            # A modified payload is rejected before invoking the evaluator.
            np.savez_compressed(run / "missions" / "dev" / right["cell_id"] / "trajectory.npz", q=np.zeros((2, 2)), actual=np.ones(2))
            pairs, _, errors = _common_duration(run, [left, right], "dev", False, study)
            self.assertEqual(pairs, [])
            self.assertTrue(errors)

    def test_initial_actual_marker_is_not_reconstructed_missing_data(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fixture.npz"
            np.savez(path, q=np.array([[0, 0], [1, 1]]), actual_blockage=np.array([1]))
            q, actual, _ = read_trajectory(path)
            self.assertEqual(len(actual), len(q))
            self.assertEqual(actual[1], 1)
            np.savez(path, q=np.array([[0, 0], [1, 1], [2, 2]]), actual=np.array([1]))
            with self.assertRaises(ValueError):
                read_trajectory(path)


if __name__ == "__main__":
    unittest.main()
