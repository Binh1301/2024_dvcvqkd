"""Small mechanical fixtures, not new scientific cloud realizations."""

import unittest
from dataclasses import replace
from unittest.mock import patch
import numpy as np
from hap_uav_cvqkd.planning.eaceg_reference import Weights, WEIGHTS, select_eaceg, run_eaceg
from hap_uav_cvqkd.planning.baselines import IEEE2019, DEFAULT_CONFIG, candidates
from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot
from hap_uav_cvqkd.planning.regions import PredictedClearRegion


class EACEGTests(unittest.TestCase):
    def snapshot(self, mask, t=0):
        return BinaryCloudSnapshot(mask, np.zeros(mask.shape), t, DEFAULT_CONFIG)

    def test_weights_simplex_and_fixed_default(self):
        self.assertEqual(WEIGHTS["W2"], Weights())
        for w in WEIGHTS.values():
            self.assertAlmostEqual(w.alpha + w.beta + w.gamma, 1)
        for args in [(-0.1, 0.5, 0.6), (0.5, 0.5, 0.5), (float("nan"), 0.5, 0.5)]:
            with self.assertRaises(ValueError):
                Weights(*args)

    def test_clear_first_and_dense_trigger(self):
        mask = np.ones((50, 50), np.uint8)
        mask[:, 26:] = 0
        r = select_eaceg(np.array([1010.0, 1000.0]), 359640, 0, self.snapshot(mask))
        self.assertTrue(r["clear_feasible"].any())
        self.assertEqual(r["eaceg_mode"], "NORMAL")
        self.assertEqual(r["candidate_predicted_blockage"][r["selected"]], 0)
        self.assertGreater(r["d"][r["selected"]], 30)
        np.testing.assert_array_equal(r["d_clear"][r["eligible"]], 0)
        self.assertAlmostEqual(
            r["S"][r["selected"]],
            0.25 * r["E"][r["selected"]] / r["E_ref_J"] + 0.15 * r["D"][r["selected"]] / r["D_ref_m"],
        )

    def test_all_blocked_escape_weighted_argmin(self):
        mask = np.ones((50, 50), np.uint8)
        mask[:, 40:] = 0
        r = select_eaceg(np.array([1000.0, 1000.0]), 359640, 0, self.snapshot(mask))
        j = r["selected"]
        self.assertEqual(r["eaceg_mode"], "ESCAPE")
        self.assertTrue(r["dense_search"])
        f = r["feasible"]
        score = (
            0.6 * r["d_clear"][f] / r["D_ref_m"]
            + 0.25 * r["E"][f] / r["E_ref_J"]
            + 0.15 * r["D"][f] / r["D_ref_m"]
        )
        self.assertAlmostEqual(r["S"][j], score.min(), places=9)
        self.assertLess(r["d"][j], 35)  # Fixture's weighted solution; never a forced Vme or vmax.

    def test_manual_inverse_ray_distance_subcell_and_clear_zero(self):
        mask = np.ones((50, 50), np.uint8)
        mask[:, 26:] = 0
        pred = self.snapshot(mask).predict_one_step()
        region = PredictedClearRegion(pred)
        boundary = (1040.0 - 5.0 - 1000 / 19) / (18 / 19)
        points = np.array([[1000.0, 1000.0], [boundary + 1, 1000.0], [boundary - 2, 1000.0]])
        np.testing.assert_allclose(region.distances(points), [boundary - 1000, 0, 2], atol=2e-12)
        clear = pred.sample_blockage(points) == 0
        np.testing.assert_allclose(region.distances(points[clear]), 0, atol=1e-12)
        self.assertAlmostEqual(pred.displacement_cells[0], -0.125)

    def test_no_region_fallback_undefined_cloud_distance(self):
        r = select_eaceg(np.array([1000.0, 1000.0]), 359640, 0, self.snapshot(np.ones((50, 50), np.uint8)))
        self.assertTrue(r["no_predicted_clear_region"])
        self.assertEqual(r["eaceg_mode"], "NO_CLEAR_REGION")
        self.assertTrue(np.isnan(r["d_clear"][r["selected"]]))
        self.assertAlmostEqual(r["S"][r["selected"]], r["S"][r["feasible"]].min(), places=9)

    def test_normalizations_constant_and_coarse_dense_identical_to_baseline(self):
        refs = IEEE2019.references()
        self.assertAlmostEqual(refs[0], np.sqrt(2) * 2000)
        self.assertAlmostEqual(refs[1], float(np.max(IEEE2019.power(np.linspace(0, 35, 10001)))))
        for t in [0, 999]:
            for mask in [np.zeros((50, 50), np.uint8), np.ones((50, 50), np.uint8)]:
                q = np.array([1000.0, 1000.0])
                r = select_eaceg(q, 359640, 0, self.snapshot(mask, t))
                self.assertEqual((r["D_ref_m"], r["E_ref_J"]), refs)
                original = candidates(q, 359640, dense=r["dense_search"])
                np.testing.assert_array_equal(r["q"], original["q"])

    def test_constant_slot_velocity_speed_budget_domain_and_termination(self):
        c = replace(DEFAULT_CONFIG, energy_j=450.0, initial_xy=(0.0, 0.0))
        a, m = run_eaceg(np.zeros((9, 50, 50), np.uint8), c, horizon=8)
        self.assertEqual(m["termination_reason"], "NO_FEASIBLE_ACTION")
        self.assertTrue(np.all(a["remaining"] >= 0))
        self.assertLessEqual(a["energy"].sum(), 450.0)
        self.assertTrue(np.all((a["q"] >= 0) & (a["q"] <= 2000)))
        v = np.diff(a["q"], axis=0) / c.dt_s
        np.testing.assert_allclose(v, a["action_velocity"], atol=0, rtol=0)
        self.assertTrue(np.all(np.linalg.norm(v, axis=1) <= 35 + 1e-9))
        np.testing.assert_allclose(a["energy"][1:], IEEE2019.power(np.linalg.norm(v, axis=1)) * c.dt_s)
        for fraction in [0.2, 0.5, 0.9]:
            positions = a["q"][:-1] + fraction * c.dt_s * a["action_velocity"]
            np.testing.assert_allclose((positions - a["q"][:-1]) / (fraction * c.dt_s), v, atol=1e-12)

    def test_prediction_actual_timestamp_and_no_future_leak(self):
        a = np.zeros((3, 50, 50), np.uint8)
        b = a.copy()
        b[1:] = 1
        x, m = run_eaceg(a, horizon=1)
        y, _ = run_eaceg(b, horizon=1)
        np.testing.assert_array_equal(x["q"], y["q"])
        self.assertEqual(y["predicted_selected"][0], 0)
        self.assertEqual(y["actual"][1], 1)
        self.assertEqual(m["decision_query_times"], [0.0])
        self.assertTrue(m["actual_evaluated_after_path_frozen"])

    def test_tie_break_deterministic_no_energy_feasible(self):
        s = self.snapshot(np.zeros((50, 50), np.uint8))
        q = np.array([1000.0, 1000.0])
        r = select_eaceg(q, 359640, 0, s, Weights(1, 0, 0))
        z = select_eaceg(q, 359640, 0, s, Weights(1, 0, 0))
        self.assertEqual(r["selected"], z["selected"])
        self.assertEqual(r["selected"], 0)
        a, m = run_eaceg(np.zeros((2, 50, 50), np.uint8), replace(DEFAULT_CONFIG, energy_j=1.0), horizon=1)
        self.assertEqual(len(a["q"]), 1)
        self.assertEqual(m["mission_slots"], 0)

    def test_episode_initial_and_terminal_censoring(self):
        from hap_uav_cvqkd.simulation.diagnostics import episodes

        r = episodes([1, 0, 1, 1], np.ones(3), np.ones(3))
        self.assertTrue(r[0]["left_truncated"])
        self.assertTrue(r[0]["recovered"])
        self.assertEqual(r[0]["active_blocked_s"], 0)
        self.assertTrue(r[1]["right_censored"])
        self.assertIsNone(r[1]["delay_s"])
        self.assertEqual(sum(e["active_blocked_s"] for e in r), 2)

    def test_GIF_post_end_state_has_no_new_service(self):
        from hap_uav_cvqkd.simulation.diagnostics import state

        a = dict(
            q=np.array([[0.0, 0.0], [1.0, 0.0]]),
            energy=np.array([0.0, 126.0]),
            remaining=np.array([1000.0, 874.0]),
            actual=np.array([1, 0]),
            clear_total=np.array([0.0, 1.0]),
            predicted_selected=np.array([0]),
            escape=np.array([True]),
            no_clear_region=np.array([False]),
        )
        end = state(a, 1)
        later = state(a, 3000)
        self.assertEqual(later["cumulative_clear_s"], end["cumulative_clear_s"])
        self.assertEqual(later["cumulative_energy_j"], end["cumulative_energy_j"])
        self.assertEqual(later["mode"], "ENDED")
        self.assertIsNone(later["actual_blockage"])
        self.assertIsNone(later["speed_mps"])
        self.assertIsNone(later["predicted_blockage"])


if __name__ == "__main__":
    unittest.main()
