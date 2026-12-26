import unittest
from dataclasses import replace
from unittest.mock import patch
import numpy as np

from hap_uav_cvqkd.cloud.geometry import DemoConfig, power, candidates, minimum_power_speed
from hap_uav_cvqkd.cloud.information import (
    CLOUD_MODES,
    BinaryCloudSequence,
    FiveGreedyProtocol,
    simulate_five_greedy,
    finish_five_greedy,
    select_cloud_aware,
    fixed_references,
)


class CloudInformationTests(unittest.TestCase):
    def setUp(self):
        self.c = replace(DemoConfig(), energy_j=6500.0, initial_xy=(285.0, 1000.0))
        self.p = FiveGreedyProtocol(mission_slots=10)
        self.masks = np.zeros((11, 50, 50), np.uint8)
        self.masks[1:, :, 8:] = 1

    def run_mode(self, mode, masks=None, finish=True):
        masks = self.masks if masks is None else masks
        cloud = BinaryCloudSequence(masks, np.zeros_like(masks, float), self.c)
        missions = simulate_five_greedy(cloud, self.c, self.p, cloud_mode=mode)
        queries = cloud.requested_times.copy()
        if finish:
            finish_five_greedy(missions, cloud, self.c)
        return missions, cloud, queries

    def test_01_current_reads_only_current(self):
        missions, _, queries = self.run_mode("current_state")
        self.assertEqual(queries, [r["decision_slot"] for m in missions for r in m["records"]])

    def test_02_predictive_does_not_read_actual_future(self):
        missions, _, queries = self.run_mode("one_step_prediction")
        self.assertEqual(queries, [r["decision_slot"] for m in missions for r in m["records"]])
        for m in missions:
            self.assertNotIn("candidate_arrival_blockage", m["records"][0])

    def test_03_offline_reads_exact_actual_next_frame_and_no_forecast(self):
        with patch(
            "hap_uav_cvqkd.cloud.information.BinaryCloudSnapshot.predict_one_step",
            side_effect=AssertionError("Offline must not forecast"),
        ):
            missions, cloud, queries = self.run_mode("offline_perfect_foresight")
        self.assertEqual(
            queries,
            [t for m in missions for r in m["records"] for t in [r["decision_slot"], r["arrival_slot"]]],
        )
        for m in missions:
            for r in m["records"]:
                f = r["feasible"]
                expected = cloud.snapshot(r["arrival_slot"]).sample_blockage(r["q"][f])
                np.testing.assert_array_equal(expected, r["candidate_decision_blockage"][f])

    def test_04_nplus2_cannot_change_current_offline_action(self):
        changed = self.masks.copy()
        changed[2:] = 1 - changed[2:]
        first, _, _ = self.run_mode("offline_perfect_foresight")
        second, _, _ = self.run_mode("offline_perfect_foresight", changed)
        for a, b in zip(first, second):
            np.testing.assert_array_equal(a["states"][1]["q"], b["states"][1]["q"])

    def test_05_all_modes_evaluate_actual_arrival_not_current(self):
        masks = np.zeros_like(self.masks)
        masks[1:] = 1
        for mode in CLOUD_MODES:
            missions, _, _ = self.run_mode(mode, masks)
            for m in missions:
                self.assertEqual(m["states"][0]["actual_link_blocked"], 0)
                self.assertEqual(m["states"][1]["actual_link_blocked"], 1)

    def test_06_clear_first_and_offline_endpoint_invariant(self):
        for mode in CLOUD_MODES:
            missions, _, _ = self.run_mode(mode)
            for alg, m in enumerate(missions):
                for k, r in enumerate(m["records"]):
                    j = r["selected"]
                    if alg and j is not None and r["clear_feasible"].any():
                        self.assertEqual(r["candidate_decision_blockage"][j], 0)
                        if mode == "offline_perfect_foresight":
                            self.assertEqual(m["states"][k + 1]["actual_link_blocked"], 0)

    def test_07_same_budget_and_actual_slot_energy(self):
        for mode in CLOUD_MODES:
            missions, _, _ = self.run_mode(mode)
            for m in missions:
                self.assertLessEqual(sum(s["energy"] for s in m["states"]), self.c.energy_j)
                self.assertAlmostEqual(
                    sum(s["energy"] for s in m["states"]) + m["states"][-1]["remaining"], self.c.energy_j
                )
                for previous, current in zip(m["states"][:-1], m["states"][1:]):
                    expected = (
                        float(power(np.linalg.norm(current["q"] - previous["q"]) / self.c.dt_s)) * self.c.dt_s
                    )
                    self.assertAlmostEqual(current["energy"], expected)
                    self.assertAlmostEqual(previous["remaining"] - current["remaining"], expected)

    def test_08_speed_and_domain(self):
        for mode in CLOUD_MODES:
            missions, _, _ = self.run_mode(mode)
            for m in missions:
                q = np.array([s["q"] for s in m["states"]])
                self.assertTrue(np.all((q >= 0) & (q <= self.c.side_m)))
                self.assertTrue(
                    np.all(np.linalg.norm(np.diff(q, axis=0), axis=1) <= self.c.vmax_m_s * self.c.dt_s + 1e-9)
                )

    def test_09_stationary_identical_in_all_modes(self):
        outputs = [self.run_mode(mode)[0][0] for mode in CLOUD_MODES]
        for m in outputs[1:]:
            for key in ["q", "remaining", "energy", "actual_link_blocked", "clear_total"]:
                np.testing.assert_array_equal(
                    [s[key] for s in outputs[0]["states"]], [s[key] for s in m["states"]]
                )

    def test_10_identical_information_identical_paths(self):
        masks = np.zeros_like(self.masks)
        outputs = [self.run_mode(mode, masks)[0] for mode in CLOUD_MODES]
        for other in outputs[1:]:
            for a, b in zip(outputs[0], other):
                np.testing.assert_array_equal([s["q"] for s in a["states"]], [s["q"] for s in b["states"]])

    def test_11_perfect_transport_prediction_equals_offline(self):
        initial = np.zeros((400, 400), np.uint8)
        initial[:, 65:95] = 1
        masks = np.array([np.roll(initial, -k, axis=1) for k in range(11)])
        pred, _, _ = self.run_mode("one_step_prediction", masks)
        offline, _, _ = self.run_mode("offline_perfect_foresight", masks)
        for a, b in zip(pred, offline):
            np.testing.assert_array_equal([s["q"] for s in a["states"]], [s["q"] for s in b["states"]])

    def test_12_all82_current_clear_but_actual_next_partially_blocked(self):
        current, _, _ = self.run_mode("current_state")
        offline, _, _ = self.run_mode("offline_perfect_foresight")
        r = current[1]["records"][0]
        s = offline[1]["records"][0]
        self.assertEqual(r["feasible"].sum(), 82)
        np.testing.assert_array_equal(r["candidate_blockage"], np.zeros(82, np.uint8))
        self.assertTrue(s["clear_feasible"].any())
        self.assertTrue(np.any(s["candidate_arrival_blockage"] == 1))
        self.assertNotEqual(r["selected"], s["selected"])
        self.assertEqual(current[1]["states"][1]["actual_link_blocked"], 1)
        self.assertEqual(offline[1]["states"][1]["actual_link_blocked"], 0)

    def test_13_all_blocked_fallback_does_not_terminate(self):
        for mode in CLOUD_MODES:
            missions, _, _ = self.run_mode(mode, np.ones_like(self.masks))
            for m in missions[1:]:
                self.assertGreater(len(m["states"]), 1)
                self.assertEqual(m["records"][0]["selection_mode"], "FALLBACK_ALL")

    def test_14_insufficient_energy_terminates_without_charge(self):
        c = replace(self.c, energy_j=1.0)
        for mode in CLOUD_MODES:
            cloud = BinaryCloudSequence(self.masks, np.zeros_like(self.masks, float), c)
            for m in simulate_five_greedy(cloud, c, self.p, cloud_mode=mode):
                self.assertEqual(len(m["states"]), 1)
                self.assertEqual(m["states"][0]["remaining"], 1.0)
                self.assertTrue(m["termination_reason"].startswith("NO_FEASIBLE"))

    def test_15_future_map_and_horizon_api_guards(self):
        cloud = BinaryCloudSequence(self.masks, np.zeros_like(self.masks, float), self.c)
        r = candidates(np.array(self.c.initial_xy), self.c.energy_j, 0.0, self.c, minimum_power_speed(self.c))
        for mode in ["current_state", "one_step_prediction"]:
            with self.assertRaises(ValueError):
                select_cloud_aware(
                    r,
                    1,
                    cloud.snapshot(0),
                    references=fixed_references(self.c),
                    cloud_mode=mode,
                    arrival_snapshot=cloud.snapshot(1),
                )
        with self.assertRaises(ValueError):
            select_cloud_aware(
                r,
                1,
                cloud.snapshot(0),
                references=fixed_references(self.c),
                cloud_mode="offline_perfect_foresight",
                arrival_snapshot=cloud.snapshot(2),
            )

    def test_16_legacy_prediction_boolean_preserved(self):
        cloud = BinaryCloudSequence(self.masks, np.zeros_like(self.masks, float), self.c)
        old = simulate_five_greedy(cloud, self.c, self.p, one_step_prediction=True)
        new = simulate_five_greedy(cloud, self.c, self.p, cloud_mode="one_step_prediction")
        for a, b in zip(old, new):
            np.testing.assert_array_equal([s["q"] for s in a["states"]], [s["q"] for s in b["states"]])


if __name__ == "__main__":
    unittest.main()
