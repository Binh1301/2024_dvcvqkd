"""CPU planner contracts and tiny diagnostics, not study evaluation results."""
from dataclasses import replace
import copy
import unittest
from unittest.mock import patch

import numpy as np

from hap_uav_cvqkd.resources import config
from hap_uav_cvqkd.planning.eaceg import select_eaceg
from hap_benchmark.environment import PolicyObservation, ReadOnlySnapshot
from hap_benchmark.policies import NativePolicy
from hap_benchmark.search import SearchPolicy, _Node, forecast
from cpu_benchmark.planners import METHODS, CONFIGS, CpuSearchPolicy, make, _exact_key

STATS = {"ubar": .7, "ebar": 132.}


def observation(mask=None, **kwargs):
    cfg = config()
    mask = np.zeros((50, 50), np.uint8) if mask is None else mask
    state = dict(q=np.asarray(cfg.initial_xy), remaining_j=cfg.energy_j,
                 heading_rad=0., slot=0, past_clear_slots=0,
                 current=ReadOnlySnapshot(mask, 0., cfg), cfg=cfg)
    state.update(kwargs)
    return PolicyObservation(**state)


class CpuPlannerTests(unittest.TestCase):
    def test_fixed_cpu_panel_and_configuration(self):
        self.assertEqual(METHODS, ("eaceg", "ltr_v1", "beam", "mcts", "cem"))
        self.assertEqual((CONFIGS["beam"]["horizon"], CONFIGS["beam"]["width"]), (3, 4))
        self.assertEqual((CONFIGS["mcts"]["horizon"], CONFIGS["mcts"]["simulations"]), (5, 32))
        self.assertEqual(CONFIGS["mcts"]["rollout_policy"], "native_EACEG")
        self.assertEqual((CONFIGS["cem"]["horizon"], CONFIGS["cem"]["population"], CONFIGS["cem"]["iters"]), (5, 32, 3))

    def test_frozen_native_adapters_unchanged(self):
        obs = observation()
        for method in ("eaceg", "ltr_v1"):
            actual = make(method, 42, STATS).act(obs)
            expected = NativePolicy(method).act(obs)
            self.assertEqual(actual["selected"], expected["selected"])
            for key in ("q", "E", "feasible", "candidate_predicted_blockage"):
                np.testing.assert_array_equal(actual[key], expected[key])
            if method == "ltr_v1":
                np.testing.assert_array_equal(actual["rank_scores"], expected["rank_scores"])

    def test_exact_key_distinguishes_subpixel_energy_heading_history(self):
        node = _Node(np.array([300., 400.]), 132., .5, 10, 8, (1, 2))
        base = _exact_key(node)
        for changed in (replace(node, q=np.array([np.nextafter(300., np.inf), 400.])),
                        replace(node, remaining=np.nextafter(132., np.inf)),
                        replace(node, heading=np.nextafter(.5, np.inf)),
                        replace(node, slot=11), replace(node, clear=9)):
            self.assertNotEqual(base, _exact_key(changed))

    def test_cached_beam_cem_match_original_bit_exact(self):
        obs = observation()
        for method in ("beam", "cem"):
            actual = make(method, 19, STATS).act(obs)
            original = SearchPolicy(method, CONFIGS[method], 19, STATS["ubar"], STATS["ebar"]).act(obs)
            self.assertEqual(actual["selected"], original["selected"])
            self.assertEqual(actual["search_metadata"]["selected_branch_proxy"],
                             original["search_metadata"]["selected_branch_proxy"])
            self.assertEqual(actual["search_metadata"]["selected_branch_actions"],
                             original["search_metadata"]["selected_branch_actions"])
            if method == "cem":
                self.assertGreater(actual["search_metadata"]["candidate_cache_hits"], 0)

    def test_eaceg_rollout_selector_is_exact_and_mcts_cache_transparent(self):
        rng = np.random.default_rng(85)
        masks = [np.zeros((50, 50), np.uint8), rng.integers(0, 2, (50, 50), dtype=np.uint8)]
        for mask in masks:
            obs = observation(mask)
            cached = CpuSearchPolicy("mcts", CONFIGS["mcts"], 19, STATS)
            uncached = CpuSearchPolicy("mcts", CONFIGS["mcts"], 19, STATS, cache=False)
            actual = cached.act(obs)
            expected = uncached.act(obs)
            self.assertEqual(actual["selected"], expected["selected"])
            self.assertEqual(actual["search_metadata"]["root_children"], expected["search_metadata"]["root_children"])
            self.assertEqual(actual["search_metadata"]["rollout_policy"], "native_EACEG")
            self.assertEqual(sum(r["visits"] for r in actual["search_metadata"]["root_children"]), 32)
            node = _Node(obs.q, obs.remaining_j, obs.heading_rad, obs.slot)
            record = cached._eaceg_record(node)
            native = select_eaceg(obs.q, obs.remaining_j, obs.heading_rad, obs.current,
                                  references=cached._native_refs)
            self.assertEqual(record["selected"], native["selected"])
            np.testing.assert_array_equal(record["S"], native["S"])
            cached._eaceg_record(node)
            self.assertGreater(cached._cpu_counts["eaceg_record_cache_hits"], 0)
            first_value = cached._rollout_value(node)
            executed = cached._cpu_counts["rollout_steps_executed"]
            second_value = cached._rollout_value(node)
            self.assertEqual(first_value, second_value)
            self.assertEqual(cached._cpu_counts["rollout_steps_executed"], executed)
            self.assertGreater(cached._cpu_counts["rollout_value_cache_hits"], 0)

    def test_virtual_eaceg_forecast_keeps_native_guards_and_exact_cumulative_map(self):
        rng = np.random.default_rng(109)
        obs = observation(rng.integers(0, 2, (50, 50), dtype=np.uint8))
        policy = make("mcts", 19, STATS)
        policy.act(obs)
        virtual = policy._view(_Node(obs.q, obs.remaining_j-400, 0., 2, 1, (1, 1)))
        predicted = virtual.current.predict_one_step()
        self.assertEqual(predicted.source_time_s, virtual.current.time_s)
        self.assertEqual(predicted.horizon_s, obs.cfg.dt_s)
        self.assertIs(predicted.mask, virtual.current.mask)
        q = rng.uniform(0, obs.cfg.side_m, (1000, 2))
        np.testing.assert_array_equal(virtual.current.sample_blockage(q), forecast(obs.current, 2).sample_blockage(q))
        np.testing.assert_array_equal(predicted.sample_blockage(q), forecast(obs.current, 3).sample_blockage(q))
        native = select_eaceg(virtual.q, virtual.remaining_j, virtual.heading_rad, virtual.current)
        self.assertTrue(native["feasible"][native["selected"]])

    def test_no_future_tape_is_accepted_and_rng_resume_exact(self):
        obs = observation()
        for method in ("mcts", "cem"):
            policy = make(method, 45, STATS)
            policy.act(obs)
            state = copy.deepcopy(policy.state_dict())
            expected = policy.act(obs)
            resumed = make(method, 123, STATS)
            resumed.load_state_dict(state)
            actual = resumed.act(obs)
            self.assertEqual(actual["selected"], expected["selected"])
            self.assertEqual(actual["search_metadata"], expected["search_metadata"])
        self.assertFalse(hasattr(obs, "tape"))
        self.assertFalse(hasattr(obs, "seed"))

    def test_terminal_and_last_slot_cpu_smoke(self):
        for method in ("beam", "mcts", "cem"):
            policy = make(method, 92, STATS)
            self.assertIsNone(policy.act(observation(remaining_j=0))["selected"])
            actual = policy.act(observation(slot=2999))
            self.assertTrue(actual["feasible"][actual["selected"]])

    def test_interrupted_search_rewinds_uncommitted_rng(self):
        obs = observation()
        policy = make("mcts", 771, STATS)
        initial = copy.deepcopy(policy.state_dict())
        def interrupted(root, record, rng):
            rng.random(20)
            raise KeyboardInterrupt("synthetic interruption before action commit")
        with patch.object(policy, "_mcts", side_effect=interrupted):
            with self.assertRaises(KeyboardInterrupt):
                policy.act(obs)
        self.assertEqual(policy.state_dict(), initial)
        self.assertFalse(policy._candidate_cache)
        actual = policy.act(obs)
        reference = make("mcts", 771, STATS).act(obs)
        self.assertEqual(actual["selected"], reference["selected"])
        self.assertEqual(actual["search_metadata"], reference["search_metadata"])


if __name__ == "__main__":
    unittest.main()
