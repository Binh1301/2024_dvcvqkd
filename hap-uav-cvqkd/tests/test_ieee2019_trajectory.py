"""Bounded mechanics fixtures; these are not the scientific cloud realizations."""

import unittest
from dataclasses import replace
import numpy as np
from hap_uav_cvqkd.planning.baselines import (
    IEEE2019,
    LEGACY2018,
    DEFAULT_CONFIG,
    energy_validation,
    adaptive_weight,
    candidate_offsets,
    candidates,
    select_candidate,
    run_mission,
)
from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot, adaptive_lambda
from hap_uav_cvqkd.cloud.geometry import power as legacy_power


class IEEE2019TrajectoryTests(unittest.TestCase):
    def test_paper_targets_and_units(self):
        r = energy_validation()
        for key, expected in [
            ("P0_W", 79.85628),
            ("Pi_W", 88.62794),
            ("P_hover_W", 168.48422),
            ("V_me_m_s", 10.21169),
            ("P_min_W", 125.99078),
            ("V_mr_m_s", 18.29448),
            ("P35_W", 506.71410),
        ]:
            self.assertAlmostEqual(r[key], expected, places=4)
        self.assertEqual(IEEE2019.W_N, 20.0)
        self.assertEqual(r["full_endurance_slots"], 2854)
        self.assertAlmostEqual(r["max_endurance_s"], 2854.49458, places=4)

    def test_legacy_reproduction_is_explicit(self):
        v = np.linspace(0, 35, 351)
        np.testing.assert_allclose(LEGACY2018.power(v), legacy_power(v), rtol=0, atol=1e-12)
        self.assertNotEqual(IEEE2019.P0, LEGACY2018.P0)

    def test_references_and_AEG_equivalence(self):
        d, e = IEEE2019.references()
        self.assertAlmostEqual(d, np.sqrt(2) * 2000)
        self.assertAlmostEqual(e, 506.7141036024)
        for remaining in np.linspace(0, 359640, 100):
            self.assertEqual(adaptive_weight(remaining, 359640), adaptive_lambda(remaining, 359640, 0.03))
        self.assertEqual(adaptive_weight(0, 359640), 0.3)

    def test_coarse_dense_rings_and_prefix(self):
        c = DEFAULT_CONFIG
        q = np.array([300.0, 400.0])
        r = candidates(q, c.energy_j)
        self.assertEqual(len(r["q"]), 98)
        for radius in [0, IEEE2019.v_me, IEEE2019.v_mr, 35.0]:
            self.assertTrue(np.any(abs(r["d"] - radius) < 1e-10))
        self.assertFalse(np.any(abs(r["d"] - 21.5594955) < 1e-6))
        d = candidates(q, c.energy_j, dense=True)
        np.testing.assert_array_equal(d["q"][: len(r["q"])], r["q"])
        self.assertGreater(len(d["q"]), 12000)

    def test_energy_and_domain_filter(self):
        c = DEFAULT_CONFIG
        r = candidates([0.0, 0.0], float(IEEE2019.power(IEEE2019.v_me)))
        self.assertFalse(r["feasible"][0])
        self.assertTrue(r["feasible"].any())
        self.assertTrue(np.all(r["q"][r["feasible"]] >= 0))
        self.assertTrue(np.all(r["d"][r["feasible"]] <= 35 + 1e-9))

    def test_clear_first_overrides_minimum_energy_radius(self):
        c = DEFAULT_CONFIG
        mask = np.ones((50, 50), np.uint8)
        mask[:, 26:] = 0
        # Forecast Clear boundary lies ~31.67 m to the right of this UAV.
        q = np.array([1010.0, 1000.0])
        current = BinaryCloudSnapshot(mask, np.zeros(mask.shape), 0.0, c)
        r = select_candidate(q, c.energy_j, 0.0, "EG", current)
        j = r["selected"]
        self.assertGreater(r["clear_feasible"].sum(), 0)
        self.assertEqual(r["candidate_predicted_blockage"][j], 0)
        self.assertGreater(r["d"][j], 30.0)

    def test_escape_only_without_clear_and_fallback_when_no_region(self):
        c = DEFAULT_CONFIG
        mask = np.ones((50, 50), np.uint8)
        mask[:, 40:] = 0
        current = BinaryCloudSnapshot(mask, np.zeros(mask.shape), 0.0, c)
        r = select_candidate(np.array([1000.0, 1000.0]), c.energy_j, 0.0, "CE-EG", current)
        self.assertTrue(r["escape_mode"])
        self.assertTrue(r["dense_search"])
        self.assertEqual(
            r["predicted_clear"] if "predicted_clear" in r else int(r["clear_feasible"].sum()), 0
        )
        self.assertAlmostEqual(r["d"][r["selected"]], 35.0)
        current = BinaryCloudSnapshot(np.ones((50, 50), np.uint8), np.zeros(mask.shape), 0.0, c)
        r = select_candidate(np.array([1000.0, 1000.0]), c.energy_j, 0.0, "CE-EG", current)
        self.assertFalse(r["escape_mode"])
        self.assertTrue(r["no_clear_region"])
        self.assertAlmostEqual(r["d"][r["selected"]], IEEE2019.v_me)

    def test_no_cloud_EG_CE_identity_and_actual_separate(self):
        masks = np.zeros((9, 50, 50), np.uint8)
        eg, em = run_mission("EG", masks, horizon=8)
        ce, cm = run_mission("CE-EG", masks, horizon=8)
        for key in ["q", "remaining", "energy", "distance", "actual", "predicted_selected", "selected"]:
            np.testing.assert_array_equal(eg[key], ce[key])
        self.assertTrue(em["actual_evaluated_after_path_frozen"])
        self.assertEqual(em["decision_query_times"], list(range(8)))
        self.assertEqual(em["termination_reason"], "HORIZON_REACHED")
        self.assertTrue(np.all(abs(np.linalg.norm(np.diff(eg["q"], axis=0), axis=1) - IEEE2019.v_me) < 1e-9))
        changed = masks.copy()
        changed[1:] = 1
        a, _ = run_mission("EG", changed, horizon=1)
        self.assertEqual(a["predicted_selected"][0], 0)
        self.assertEqual(a["actual"][1], 1)

    def test_stationary_budget_and_terminal_censor(self):
        c = replace(DEFAULT_CONFIG, energy_j=float(IEEE2019.power(0)) * 3 + 0.1)
        a, m = run_mission("Stationary", np.ones((9, 50, 50), np.uint8), cfg=c, horizon=8)
        self.assertEqual(len(a["q"]) - 1, 3)
        self.assertEqual(m["termination_reason"], "NO_FEASIBLE_HOVER")
        self.assertAlmostEqual(a["remaining"][-1], 0.1)
        self.assertEqual(a["clear_total"][-1], 0)
        self.assertEqual(a["blocked_total"][-1], 3)
        np.testing.assert_array_equal(a["q"], np.tile(c.initial_xy, (4, 1)))


if __name__ == "__main__":
    unittest.main()
