"""Portable numerical regression against actual native-produced fixtures."""

from __future__ import annotations
import ast
import json
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from hap_uav_cvqkd.resources import RESOURCE_ROOT, config, read, verify_resources
from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot
from hap_uav_cvqkd.cloud.weather import representative, synthetic
from hap_uav_cvqkd.learning.ranker import load_frozen, frozen_selection
from hap_uav_cvqkd.learning.base_features import Observation
from hap_uav_cvqkd.planning.ltr_eaceg import select
from hap_uav_cvqkd.qkd import terminal_key
from hap_uav_cvqkd.simulation.mission import run, ALGORITHMS, validate


class ScientificRegression(unittest.TestCase):
    def test_frozen_resource_integrity(self):
        self.assertGreater(len(verify_resources()["files"]), 40)

    def test_actual_native_candidates_features_scores_and_action(self):
        cfg = config()
        with np.load(RESOURCE_ROOT / "native_regression_fixture.npz", allow_pickle=False) as z:
            f = {key: z[key] for key in z.files}
        snapshot = BinaryCloudSnapshot(representative(40)[0], np.zeros((50, 50)), 0.0, cfg)
        o = Observation(f["q"], float(f["remaining"]), 0.0, int(f["slot"]), 0)
        s = frozen_selection()["selected_hybrid"]
        r = select(
            o,
            snapshot,
            load_frozen(),
            kind=s["kind"],
            policy=s["policy"],
            horizon=s["horizon"],
            schema=s["schema"],
            threshold=s["threshold"],
            return_features=True,
        )
        for expected, key in [
            ("candidate_q", "q"),
            ("predicted", "candidate_predicted_blockage"),
            ("ids", "score_indices"),
            ("scores", "rank_scores"),
            ("features", "feature_matrix"),
        ]:
            np.testing.assert_array_equal(f[expected], r[key])
        self.assertEqual(int(f["selected"]), r["selected"])

    def test_original_complete_prefix_PE_exposure_and_key(self):
        with np.load(RESOURCE_ROOT / "native_regression_fixture.npz", allow_pickle=False) as z:
            bits, estimate, exposure = terminal_key(z["key_q"], z["key_actual"])
            if sys.platform == "win32":
                # Keep the original same-platform/native fixture contract exact.
                np.testing.assert_array_equal(exposure, z["key_exposure"])
                self.assertEqual(bits, float(z["key_bits"]))
            else:
                from hap_uav_cvqkd.portability import pe_fixture_diagnostic

                report = pe_fixture_diagnostic()
                self.assertTrue(report["exposure_within_budget"], report)
                self.assertTrue(report["key_within_budget"], report)
                self.assertTrue(report["PE_counts_match"], report)
        self.assertEqual(estimate["physical_label"], "PE-limited finite-size key estimate")
        self.assertFalse(estimate["composable_security_ready"])

    def test_all_six_short_paths_actions_and_service_match_native(self):
        masks = representative(40)
        for name in ALGORITHMS:
            actual, _ = run(name, masks, horizon=8)
            with np.load(RESOURCE_ROOT / "missions" / f"{name}_p40.npz", allow_pickle=False) as expected:
                for key in ["q", "energy", "remaining", "actual"]:
                    np.testing.assert_array_equal(actual[key], expected[key][:9])
                np.testing.assert_array_equal(actual["selected"], expected["selected"][:8])
                np.testing.assert_array_equal(
                    actual["clear_total"], np.r_[0.0, np.cumsum(expected["actual"][1:9] == 0)]
                )

    def test_all_24_saved_full_mission_constraints_and_blockage(self):
        cfg = config()
        metrics = read(RESOURCE_ROOT / "representative_metrics.json")
        for p in [20, 40, 60, 80]:
            masks = representative(p)
            for name in ALGORITHMS:
                with np.load(RESOURCE_ROOT / "missions" / f"{name}_p{p}.npz", allow_pickle=False) as z:
                    arrays = {k: z[k] for k in z.files}
                validate(arrays, cfg)
                iy, ix = BinaryCloudSnapshot(masks[0], np.zeros((50, 50)), 0.0, cfg).indices(arrays["q"])
                np.testing.assert_array_equal(arrays["actual"], masks[np.arange(len(arrays["q"])), iy, ix])
                row = next(r for r in metrics if r["algorithm"] == name and r["coverage_percent"] == p)
                self.assertEqual(len(arrays["q"]) - 1, row["mission_duration_s"])
                self.assertEqual(int(np.sum(arrays["actual"][1:] == 0)), row["unblocked_duration_s"])
                self.assertEqual(float(arrays["energy"].sum()) / 1000, row["propulsion_energy_kJ"])

    def test_model_early_stopping_prediction_is_preserved(self):
        import xgboost as xgb

        model = load_frozen()
        x = np.zeros((3, 32), np.float32)
        native = model.get_booster().predict(xgb.DMatrix(x), iteration_range=(0, 26))
        np.testing.assert_array_equal(model.predict(x), native)
        self.assertEqual(model.get_booster().num_boosted_rounds(), 41)

    def test_unknown_or_excluded_weather_seed_is_rejected(self):
        with self.assertRaises(ValueError):
            representative(40, 20261111)
        with self.assertRaises(ValueError):
            synthetic(20261111, 40, 2)

    def test_NO_imports_from_results_or_original_packages(self):
        import hap_uav_cvqkd

        root = Path(hap_uav_cvqkd.__file__).parent
        for path in root.rglob("*.py"):
            tree = ast.parse(path.read_text("utf-8-sig"))
            for node in ast.walk(tree):
                names = (
                    [n.name for n in node.names]
                    if isinstance(node, ast.Import)
                    else [node.module or ""]
                    if isinstance(node, ast.ImportFrom)
                    else []
                )
                self.assertFalse(
                    any(
                        n.split(".")[0] in ["src", "results", "ltr_eaceg_planner", "xgboost_planner"]
                        for n in names
                    ),
                    str(path),
                )

    def test_publication_scope_is_refused(self):
        from hap_uav_cvqkd.cli import main

        with self.assertRaises(SystemExit) as error:
            main(["--scope", "publication"], command="demo")
        self.assertEqual(error.exception.code, 2)

    def test_archived_dataset_roles_are_disjoint_and_original(self):
        from hap_uav_cvqkd.learning.dataset import load_role

        train, x = load_role("train")
        calibration, y = load_role("calibration")
        self.assertEqual((len(train), len(calibration), x.shape[1], y.shape[1]), (942, 96, 32, 32))
        self.assertFalse({r["seed"] for r in train} & {r["seed"] for r in calibration})

    def test_reserved_seed_hash_guard(self):
        import hashlib

        denied = hashlib.sha256(b"20261226").hexdigest()
        with patch(
            "hap_uav_cvqkd.cloud.weather.read",
            side_effect=[{"excluded_original_internal_test_seeds": []}, {"hashes": [denied]}],
        ):
            with self.assertRaises(ValueError):
                synthetic(20261226, 40, 2)

    def test_cli_rejects_a_numeric_argument_it_cannot_use(self):
        from hap_uav_cvqkd.cli import main

        with self.assertRaises(SystemExit) as error:
            main(["--seed", "0"], command="train")
        self.assertEqual(error.exception.code, 2)

    def test_representative_plan_records_real_seed_and_horizon(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from hap_uav_cvqkd.cli import main

        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(["--mode", "representative", "--dry-run"], command="evaluate"), 0)
        plan = json.loads(output.getvalue())
        self.assertEqual(plan["settings"]["seed"], 529959808)
        self.assertEqual(plan["settings"]["horizon_slots"], 3000)

    def test_original_source_payload_and_arrays_are_bound(self):
        from hap_uav_cvqkd.qkd.source import FixedSource

        source = FixedSource().s
        evidence = read(RESOURCE_ROOT / "source_evidence.json")
        self.assertEqual(
            (source["C"], source["w"], source["VA_hex"]), (evidence["C"], evidence["w"], evidence["V_A_hex"])
        )
        self.assertEqual(source["p"].shape, (256,))
        self.assertEqual(source["alpha"].shape, (256,))


if __name__ == "__main__":
    unittest.main()
