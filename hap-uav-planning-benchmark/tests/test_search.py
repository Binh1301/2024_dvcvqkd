"""Physical, causal and algorithmic contracts; these fixtures are not results."""
from dataclasses import replace
import unittest

import numpy as np

from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot
from hap_uav_cvqkd.energy.rotary_wing import IEEE2019
from hap_uav_cvqkd.resources import config

from hap_benchmark.environment import PolicyObservation, candidate_record
from hap_benchmark.search import (
    SearchPolicy, MovementTokens, config_grid, forecast, _ProjectedCurrent,
    _slot_energy_lower_bound, _Node,
)


def observation(mask=None, **kwargs):
    cfg = config()
    mask = np.zeros((50, 50), dtype=np.uint8) if mask is None else np.asarray(mask, dtype=np.uint8)
    current = BinaryCloudSnapshot(mask, np.zeros((50, 50)), 0.0, cfg)
    values = dict(q=np.asarray(cfg.initial_xy), remaining_j=cfg.energy_j, heading_rad=0.0,
                  slot=0, past_clear_slots=0, current=current, cfg=cfg)
    values.update(kwargs)
    return PolicyObservation(**values)


class SearchTests(unittest.TestCase):
    def test_grid_counts_and_h1_dedup(self):
        self.assertEqual([len(config_grid(m)) for m in ("beam", "mcts", "cem")], [13, 15, 12])
        self.assertEqual(sum(c["horizon"] == 1 for c in config_grid("beam")), 1)

    def test_train_constants_required(self):
        for kwargs in ({}, {"ubar": 1.1, "ebar": 130}, {"ubar": .5, "ebar": 0}):
            with self.assertRaises(ValueError):
                SearchPolicy("beam", {}, **kwargs)

    def test_native_one_step_exact_and_cumulative_not_resampled(self):
        rng = np.random.default_rng(40)
        obs = observation(rng.integers(0, 2, (50, 50), dtype=np.uint8))
        q = rng.uniform(0, 2000, (1000, 2))
        np.testing.assert_array_equal(forecast(obs.current, 1).sample_blockage(q),
                                      obs.current.predict_one_step().sample_blockage(q))
        # Extending a projected snapshot is identical to one cumulative native
        # pullback, including subpixel displacements.
        virtual = _ProjectedCurrent(obs.current, 2)
        np.testing.assert_array_equal(virtual.predict_one_step().sample_blockage(q),
                                      forecast(obs.current, 3).sample_blockage(q))
        np.testing.assert_array_equal(forecast(virtual, 2).sample_blockage(q),
                                      forecast(obs.current, 4).sample_blockage(q))
        self.assertEqual(virtual.predict_one_step().displacement_m[0], -15)

    def test_beam_h1_matches_full_exhaustive_same_utility(self):
        rng = np.random.default_rng(82)
        obs = observation(rng.integers(0, 2, (50, 50), dtype=np.uint8))
        record = candidate_record(obs)
        policy = SearchPolicy("beam", {"horizon": 1, "width": 2}, ubar=.7, ebar=131.2)
        actual = policy.act(obs)
        ids = np.flatnonzero(record["feasible"])
        utilities = ((record["candidate_predicted_blockage"][ids] == 0).astype(float)
                     + .7 * np.minimum(2999, np.floor((obs.remaining_j - record["E"][ids]) / 131.2)))
        expected = int(ids[np.flatnonzero(utilities >= utilities.max() - 1e-10)[0]])
        self.assertEqual(actual["selected"], expected)
        self.assertEqual(actual["search_metadata"]["branches_generated"], len(ids))

    def test_mcts_visits_widening_and_root_max_visits(self):
        obs = observation()
        policy = SearchPolicy("mcts", {"horizon": 3, "simulations": 16}, rng_seed=72, ubar=.8, ebar=131)
        result = policy.act(obs)
        details = result["search_metadata"]
        self.assertEqual(sum(x["visits"] for x in details["root_children"]), 16)
        self.assertLessEqual(details["root_actions_visited"], int(np.ceil(2 * np.sqrt(16))))
        expected = min(details["root_children"], key=lambda x: (-x["visits"], x["action"]))["action"]
        self.assertEqual(result["selected"], expected)
        self.assertEqual(details["rollout_policy"], "uniform_physical_feasible")

    def test_search_rng_resume_exact(self):
        obs = observation()
        for method, cfg in (("mcts", {"horizon": 3, "simulations": 16}),
                            ("cem", {"horizon": 3, "population": 8, "iters": 2})):
            with self.subTest(method=method):
                first = SearchPolicy(method, cfg, 72, ubar=.8, ebar=131)
                first.act(obs)
                state = first.state_dict()
                expected = first.act(obs)
                resumed = SearchPolicy(method, cfg, 12345, ubar=.8, ebar=131)
                resumed.load_state_dict(state)
                actual = resumed.act(obs)
                self.assertEqual(expected["selected"], actual["selected"])
                self.assertEqual(expected["search_metadata"], actual["search_metadata"])

    def test_movement_tokens_across_coarse_dense_and_boundary_nodes(self):
        for mask in (np.zeros((50, 50), np.uint8), np.ones((50, 50), np.uint8)):
            for position in ([300.0, 400.0], [0.0, 0.0], [999.0, 1001.0]):
                obs = observation(mask, q=np.asarray(position))
                record = candidate_record(obs)
                tokens = MovementTokens(obs.cfg)
                tokens.verify(record, obs)
                legal = np.flatnonzero(record["feasible"])
                self.assertTrue(np.array_equal(tokens.ids(record)[legal], legal))
                if position == [0.0, 0.0]:
                    # Filtered legal index 1 is not necessarily semantic token1.
                    self.assertGreater(len(tokens.ids(record)), len(legal))

    def test_cem_fixed_work_and_mask(self):
        obs = observation(q=np.zeros(2))
        p = SearchPolicy("cem", {"horizon": 3, "population": 8, "iters": 2}, 12, .8, 131)
        out = p.act(obs)
        self.assertTrue(out["feasible"][out["selected"]])
        self.assertEqual(out["search_metadata"]["sampled_sequences"], 16)
        self.assertEqual(out["search_metadata"]["sampled_steps"], 48)

    def test_terminal_and_final_slot_respected(self):
        for method, cfg in (("beam", {"horizon": 3}), ("mcts", {"horizon": 3, "simulations": 8}),
                            ("cem", {"horizon": 3, "population": 8, "iters": 2})):
            with self.subTest(method=method):
                policy = SearchPolicy(method, cfg, 12, .8, 131)
                empty = policy.act(observation(remaining_j=0.0))
                self.assertIsNone(empty["selected"])
                final = policy.act(observation(slot=2999))
                self.assertIsNotNone(final["selected"])
                node = _Node(np.array([300., 400.]), 1000., 0., 3000, clear=1, actions=(0,))
                self.assertEqual(policy.utility(node), 1.0)

    def test_conservative_energy_envelope(self):
        cfg = config()
        lower = _slot_energy_lower_bound(cfg)
        power = IEEE2019.power(np.linspace(0, cfg.vmax_m_s + 1e-8, 100001)) * cfg.dt_s
        self.assertLess(lower, float(power.min()))
        self.assertGreater(lower, 0)
        obs = observation()
        policy = SearchPolicy("beam", {"horizon": 1}, 12, .8, 131)
        policy.act(obs)
        dead = _Node(obs.q, lower / 2, 0, 1, clear=1, actions=(0,))
        self.assertEqual(policy.utility(dead), 1.0)

    def test_policy_does_not_read_rng_on_deterministic_beam(self):
        obs = observation()
        a = SearchPolicy("beam", {"horizon": 1}, 12, .8, 131)
        before = a.state_dict()
        a.act(obs)
        self.assertEqual(a.state_dict(), before)


if __name__ == "__main__":
    unittest.main()
