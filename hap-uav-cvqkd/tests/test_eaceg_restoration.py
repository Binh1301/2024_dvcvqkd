"""Mechanical fixtures only; no scientific cloud generation or held-out access."""

import ast
import inspect
import unittest
from dataclasses import replace
from unittest.mock import patch
import numpy as np
from hap_uav_cvqkd.planning import eaceg_reference as original
from hap_uav_cvqkd.planning import eaceg as restored
from hap_uav_cvqkd.planning import baselines as ce
from hap_uav_cvqkd.planning.regions import PredictedClearRegion
from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot, AdvectedBinarySnapshot


class EACEGRestorationTests(unittest.TestCase):
    def snapshot(self, mask, cfg=ce.DEFAULT_CONFIG, t=17):
        return BinaryCloudSnapshot(mask, np.zeros(mask.shape), t, cfg)

    def assert_arrays_equal(self, a, b):
        self.assertEqual(set(a), set(b))
        for key in a:
            if key == "selection_time_s":
                continue
            if a[key].dtype.kind in "fc":
                np.testing.assert_array_equal(a[key], b[key])
            else:
                np.testing.assert_array_equal(a[key], b[key])

    def test_shared_objects_are_baseline_objects_not_reimplementations(self):
        self.assertIs(restored.PredictedClearRegion, ce.PredictedClearRegion)
        self.assertIs(original.PredictedClearRegion, ce.PredictedClearRegion)
        self.assertIs(restored.BinaryCloudSnapshot, ce.BinaryCloudSnapshot)
        self.assertIs(restored.candidates, ce.candidates)
        self.assertIs(original.candidates, ce.candidates)
        self.assertIs(original.select_cloud_aware, ce.select_cloud_aware)
        self.assertEqual(restored.ORIGINAL_WEIGHTS, original.WEIGHTS["W2"])
        self.assertEqual(restored.ALGORITHM_NAME, "EACEG")

    def test_both_selectors_call_identical_one_step_method_once(self):
        mask = np.ones((50, 50), np.uint8)
        mask[:, 27:] = 0
        q = np.array([1000.0, 1000.0])
        current = self.snapshot(mask)
        seen = []
        base = BinaryCloudSnapshot.predict_one_step

        def spy(value):
            result = base(value)
            seen.append(result)
            return result

        with patch.object(BinaryCloudSnapshot, "predict_one_step", spy):
            a = ce.select_candidate(q, 359640, 0, "CE-EG", current)
            b = restored.select_eaceg(q, 359640, 0, current)
        self.assertEqual(len(seen), 2)
        for prediction in seen:
            self.assertIs(prediction.mask, mask)
            self.assertEqual(prediction.source_time_s, 17)
            self.assertEqual(prediction.time_s, 18)
            self.assertEqual(prediction.horizon_s, 1)
            self.assertEqual(prediction.displacement_m, (-5.0, 0.0))
            self.assertEqual(prediction.displacement_cells, (-0.125, 0.0))
        for key in ["q", "feasible", "clear_feasible", "candidate_blockage", "candidate_predicted_blockage"]:
            np.testing.assert_array_equal(a[key], b[key])
        self.assertEqual(a["dense_search"], b["dense_search"])

    def test_subpixel_five_metre_shift_has_same_direct_pullback(self):
        mask = np.zeros((50, 50), np.uint8)
        mask[:, 26:] = 1
        cfg = ce.DEFAULT_CONFIG
        alpha = 1 / 19
        beta = 18 / 19
        q = np.array([[(1037 - alpha * 1000) / beta, 1000.0]])
        current = self.snapshot(mask)
        self.assertEqual(int(current.sample_blockage(q)[0]), 0)
        prediction = current.predict_one_step()
        self.assertEqual(int(prediction.sample_blockage(q)[0]), 1)
        expected = mask[25, int(np.floor((1037 + 5) / 40))]
        self.assertEqual(int(prediction.sample_blockage(q)[0]), int(expected))

    def test_distance_matches_exact_rectangle_infimum(self):
        mask = np.ones((50, 50), np.uint8)
        mask[10:15, 26:30] = 0
        mask[30:35, 5:8] = 0
        prediction = self.snapshot(mask).predict_one_step()
        region = PredictedClearRegion(prediction)
        points = np.array([[1000.0, 1000.0], [40.0, 300.0], [1200.0, 500.0], [1800.0, 1900.0], [0.0, 0.0]])
        delta = np.maximum(
            np.maximum(region.lower[None] - points[:, None], points[:, None] - region.upper[None]), 0
        )
        expected = np.sqrt(np.min(np.sum(delta**2, axis=2), axis=1))
        np.testing.assert_allclose(region.distances(points), expected, rtol=0, atol=1e-12)

    def test_zero_closure_distance_is_not_a_clear_classifier(self):
        cfg = replace(ce.DEFAULT_CONFIG, cloud_screen_altitude_m=ce.DEFAULT_CONFIG.uav_altitude_m)
        mask = np.ones((50, 50), np.uint8)
        mask[:, 26] = 0
        prediction = self.snapshot(mask, cfg).predict_one_step()
        boundary = np.array([[1075.0, 1000.0]])
        self.assertEqual(int(prediction.sample_blockage(boundary)[0]), 1)
        self.assertEqual(float(PredictedClearRegion(prediction).distances(boundary)[0]), 0.0)

    def test_escape_uses_same_clear_distance_for_identical_candidates(self):
        mask = np.ones((50, 50), np.uint8)
        mask[:, 30:] = 0
        current = self.snapshot(mask)
        q = np.array([1000.0, 1000.0])
        calls = []
        distance = PredictedClearRegion.distances

        def spy(region, points):
            result = distance(region, points)
            calls.append((points.copy(), result.copy()))
            return result

        with patch.object(PredictedClearRegion, "distances", spy):
            a = ce.select_candidate(q, 359640, 0, "CE-EG", current)
            b = restored.select_eaceg(q, 359640, 0, current)
        np.testing.assert_array_equal(a["q"], b["q"])
        self.assertEqual(b["eaceg_mode"], "ESCAPE")
        self.assertTrue(a["escape_mode"])
        candidate_calls = [x for x in calls if len(x[0]) > 1]
        self.assertEqual(len(candidate_calls), 2)
        np.testing.assert_array_equal(candidate_calls[0][0], candidate_calls[1][0])
        np.testing.assert_array_equal(candidate_calls[0][1], candidate_calls[1][1])
        f = b["feasible"]
        np.testing.assert_array_equal(b["d_clear"][f], candidate_calls[1][1])

    def test_clear_first_and_candidate_grid_equal_baseline(self):
        q = np.array([1000.0, 1000.0])
        for start in [26, 30]:
            mask = np.ones((50, 50), np.uint8)
            mask[:, start:] = 0
            current = self.snapshot(mask)
            a = ce.select_candidate(q, 359640, 0, "CE-EG", current)
            b = restored.select_eaceg(q, 359640, 0, current)
            for key in ["q", "E", "D", "feasible", "clear_feasible", "candidate_predicted_blockage"]:
                np.testing.assert_array_equal(a[key], b[key])
            if b["clear_feasible"].any():
                self.assertEqual(b["candidate_predicted_blockage"][b["selected"]], 0)

    def test_all_blocked_global_fallback_keeps_original_objective(self):
        current = self.snapshot(np.ones((50, 50), np.uint8))
        q = np.array([1000.0, 1000.0])
        a = ce.select_candidate(q, 359640, 0, "CE-EG", current)
        b = restored.select_eaceg(q, 359640, 0, current)
        self.assertTrue(a["no_clear_region"])
        self.assertTrue(b["no_predicted_clear_region"])
        self.assertEqual(b["eaceg_mode"], "NO_CLEAR_REGION")
        self.assertTrue(np.isfinite(b["S"][b["feasible"]]).all())
        expected = 0.25 * b["E"] / b["E_ref_J"] + 0.15 * b["D"] / b["D_ref_m"]
        np.testing.assert_array_equal(b["S"], expected)
        self.assertGreater(b["d"][b["selected"]], 0)

    def test_positive_score_components_and_original_selection(self):
        current = self.snapshot(np.ones((50, 50), np.uint8))
        current.mask[:, 30:] = 0
        q = np.array([1000.0, 1000.0])
        b = restored.select_eaceg(q, 359640, 0, current)
        f = b["feasible"]
        expected = 0.25 * b["E"][f] / b["E_ref_J"] + 0.15 * b["D"][f] / b["D_ref_m"]
        expected = expected + 0.60 * b["d_clear"][f] / b["D_ref_m"]
        np.testing.assert_array_equal(b["S"][f], expected)
        a = original.select_eaceg(q, 359640, 0, current, original.Weights())
        self.assertEqual(a["selected"], b["selected"])

    def test_future_actual_changes_evaluation_not_current_action(self):
        a = np.zeros((2, 50, 50), np.uint8)
        b = a.copy()
        b[1] = 1
        x, _ = restored.run_eaceg(a, horizon=1)
        y, meta = restored.run_eaceg(b, horizon=1)
        np.testing.assert_array_equal(x["q"], y["q"])
        self.assertEqual(int(y["predicted_selected"][0]), 0)
        self.assertEqual(int(y["actual"][1]), 1)
        self.assertEqual(meta["decision_query_times"], [0.0])

    def test_original_mission_arrays_reproduced_except_wall_clock(self):
        masks = np.zeros((7, 50, 50), np.uint8)
        masks[2:, :, 30:] = 1
        a, old = original.run_eaceg(masks, horizon=6)
        b, new = restored.run_eaceg(masks, horizon=6)
        self.assert_arrays_equal(a, b)
        self.assertEqual(old, new)

    def test_no_extra_information_or_tuning_API(self):
        sig = inspect.signature(restored.select_eaceg)
        self.assertEqual(list(sig.parameters), ["q", "remaining", "heading", "current", "references"])
        self.assertEqual(list(inspect.signature(restored.run_eaceg).parameters), ["masks", "cfg", "horizon"])
        tree = ast.parse(inspect.getsource(restored))
        imports = [n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
        self.assertNotIn("hap_uav_cvqkd.planning.eaceg_reference_v2", imports)
        with self.assertRaises(TypeError):
            restored.select_eaceg(None, None, None, None, horizon=20)


if __name__ == "__main__":
    unittest.main()
