"""Exact CPU Beam contracts; synthetic timing is not mission evidence."""
from __future__ import annotations
import json
import time
import unittest
import numpy as np
from hap_uav_cvqkd.resources import config
from hap_benchmark.environment import PolicyObservation, ReadOnlySnapshot, candidate_record
from hap_benchmark.search import SearchPolicy, _Node, _top_indices
from cpu_benchmark.beam_exact import ExactBeamPolicy, exact_beam, top_indices_exact, utility_exact


def observation(mask=None, *, remaining=None, slot=0, q=None):
    cfg = config()
    mask = np.zeros((50, 50), np.uint8) if mask is None else np.asarray(mask, np.uint8)
    return PolicyObservation(np.asarray(cfg.initial_xy if q is None else q, dtype=float),
                             cfg.energy_j if remaining is None else float(remaining),
                             .3, slot, 0, ReadOnlySnapshot(mask, slot * cfg.dt_s, cfg), cfg)


class ExactBeamTests(unittest.TestCase):
    def compare(self, obs, *, horizon=3, width=4, ebar=132., ubar=.7):
        cfg = dict(horizon=horizon, width=width)
        reference = SearchPolicy("beam", cfg, rng_seed=79, ubar=ubar, ebar=ebar)
        fast = ExactBeamPolicy(cfg, rng_seed=79, ubar=ubar, ebar=ebar)
        expected, actual = reference.act(obs), fast.act(obs)
        self.assertEqual(actual["selected"], expected["selected"])
        for key in expected:
            if isinstance(expected[key], np.ndarray):
                np.testing.assert_array_equal(actual[key], expected[key])
        old, new = expected["search_metadata"], actual["search_metadata"]
        self.assertEqual(set(old), set(new))
        for key in old:
            if key != "terminal_candidate_checks":
                self.assertEqual(new[key], old[key], key)
        # Honest actual-work counts may decrease when zero-tail certificates
        # are skipped. All other returned metadata is identical.
        self.assertLessEqual(new["terminal_candidate_checks"], old["terminal_candidate_checks"])
        return old, new

    def test_top_width_near_ties_exact_not_single_sort(self):
        rng = np.random.default_rng(319)
        for n in (1, 5, 30, 256):
            for count in (1, 2, 4, 16):
                values = rng.integers(0, 5, n).astype(float) + rng.integers(-3, 4, n) * 4e-11
                order = rng.permutation(n)
                paths = [(int(x // 7), int(x % 7)) for x in order]
                self.assertEqual(top_indices_exact(values, paths, count), _top_indices(values, paths, count))
        values = [1., 1. + .75e-10, 1. + 1.5e-10]
        paths = [(0,), (1,), (2,)]
        self.assertEqual(top_indices_exact(values, paths, 3), _top_indices(values, paths, 3))
        self.assertEqual(top_indices_exact([1., 1., 1.], [(1, 2), (1,), (0, 9)], 3), [2, 1, 0])

    def test_coarse_all_metadata_exact_across_boundaries(self):
        for q in ([300., 400.], [0., 0.], [999., 1001.]):
            old, new = self.compare(observation(q=q))
            self.assertEqual(old, new)

    def test_dense_all_metadata_exact(self):
        old, new = self.compare(observation(np.ones((50, 50), np.uint8)), horizon=3, width=4)
        self.assertEqual(old, new)
        self.assertGreater(new["candidates_generated"], 14000)

    def test_mixed_mask_and_coverage_candidate_sets_unchanged(self):
        rng = np.random.default_rng(53)
        for pct in (20, 40, 60, 80):
            mask = (rng.random((50, 50)) < pct / 100).astype(np.uint8)
            old, new = self.compare(observation(mask), horizon=3, width=2)
            self.assertEqual(old, new)

    def test_physical_end_and_final_slots(self):
        full = observation()
        minimum = float(candidate_record(full)["E"].min())
        for energy in (0., np.nextafter(minimum, -np.inf), minimum, 2 * minimum + 1., 320.):
            for mask in (np.zeros((50, 50), np.uint8), np.ones((50, 50), np.uint8)):
                self.compare(observation(mask, remaining=energy), horizon=3, width=2, ebar=200.)
        for slot in (2998, 2999, 3000):
            for blocked in (0, 1):
                self.compare(observation(np.full((50, 50), blocked, np.uint8), slot=slot), horizon=5, width=4)

    def test_low_tail_skip_exact_not_frontier_stopping_rule(self):
        obs = observation()
        policy = ExactBeamPolicy(dict(horizon=1, width=2), ubar=.7, ebar=200.)
        policy.act(obs)
        node = _Node(np.array([300., 400.]), 150., .3, 0, 1, ())
        self.assertFalse(policy._terminal(node))
        original = policy._terminal
        def forbidden(_):
            raise AssertionError("Zero tail must not request a terminal certificate")
        policy._terminal = forbidden
        self.assertEqual(utility_exact(policy, node), 1.)
        policy._terminal = original
        reference = SearchPolicy("beam", dict(horizon=1, width=2), ubar=.7, ebar=200.)
        reference.act(obs)
        for energy in (0., 110., 150., 199., 200., 300.):
            for slot in (0, 2999, 3000):
                test = _Node(np.array([0., 0.]), energy, .3, slot, 3, (0,))
                self.assertEqual(utility_exact(policy, test), reference.utility(test))

    def test_drop_in_function_api_and_rng_preserved(self):
        class Delegate(SearchPolicy):
            def _beam(self, root, root_record):
                return exact_beam(self, root, root_record)
        cfg = dict(horizon=3, width=4)
        delegated = Delegate("beam", cfg, rng_seed=91, ubar=.7, ebar=132.)
        before = delegated.state_dict()
        actual = delegated.act(observation())
        expected = SearchPolicy("beam", cfg, rng_seed=91, ubar=.7, ebar=132.).act(observation())
        self.assertEqual(actual["search_metadata"], expected["search_metadata"])
        self.assertEqual(delegated.state_dict(), before)

    def test_dense_timing_diagnostic(self):
        obs = observation(np.ones((50, 50), np.uint8))
        candidate_record(obs)  # Warm only immutable native geometry caches.
        cfg = dict(horizon=3, width=4)
        started = time.perf_counter_ns()
        reference = SearchPolicy("beam", cfg, 91, .7, 132.).act(obs)
        reference_ns = time.perf_counter_ns() - started
        started = time.perf_counter_ns()
        actual = ExactBeamPolicy(cfg, 91, .7, 132.).act(obs)
        fast_ns = time.perf_counter_ns() - started
        self.assertEqual(actual["search_metadata"], reference["search_metadata"])
        self.assertEqual(actual["selected"], reference["selected"])
        print(json.dumps(dict(scope="synthetic dense CPU timing; not mission evidence", candidates=len(actual["q"]),
                              reference_ms=reference_ns / 1e6, vector_ms=fast_ns / 1e6,
                              observed_ratio=reference_ns / fast_ns)), flush=True)


if __name__ == "__main__":
    unittest.main()
