import unittest
from dataclasses import replace
import numpy as np
from src.uav_algorithm_animation import DemoConfig, normalized, choose, minimum_power_speed
from src.uav_lce_comparison import RotaryWingLCE, lce_candidates
from src.uav_cloud_aware import SavedCloud, CloudSnapshot, select_cloud_aware, simulate_cloud_aware, finish_communication


class FixedSnapshot:
    def __init__(self, values):
        self.values = np.asarray(values)

    def sample(self, q):
        assert len(q) == len(self.values)
        return self.values


class CloudAwareTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = DemoConfig()
        cls.lce = RotaryWingLCE()
        cls.vme = minimum_power_speed(cls.c)

    def record(self, remaining=240000):
        return lce_candidates(np.array(self.c.initial_xy), remaining, 0., self.c, self.lce, self.vme)

    def test_clear_preference_overrides_each_objective(self):
        for alg in [1, 2, 3]:
            r = self.record()
            cheapest = choose(r, alg)
            allowed = next(i for i in range(len(r['q'])) if i != cheapest)
            a = np.ones(len(r['q']))
            a[allowed] = 0
            selected = select_cloud_aware(r, alg, FixedSnapshot(a))
            self.assertEqual(selected['selected'], allowed)
            self.assertTrue(selected['cloud_changed_choice'])
            self.assertTrue(np.all(selected['D_norm'][selected['eligible']] == 0))

    def test_all_blocked_fallback_keeps_moving(self):
        for alg in [1, 2, 3]:
            r = self.record()
            chosen = select_cloud_aware(r, alg, FixedSnapshot(np.ones(len(r['q']))))
            self.assertEqual(chosen['selected'], choose(r, alg))
            self.assertEqual(chosen['selection_mode'], 'FALLBACK_ALL')
            np.testing.assert_array_equal(chosen['eligible'], r['feasible'])

    def test_stationary_exempt_even_with_clear_alternatives(self):
        r = self.record();a = np.zeros(len(r['q']));a[0] = 1
        chosen = select_cloud_aware(r, 0, FixedSnapshot(a))
        self.assertEqual(chosen['selected'], 0)
        self.assertEqual(chosen['candidate_blockage'][0], 1)
        self.assertEqual(chosen['eligible'].sum(), 1)

    def test_normalization_uses_eligible_not_physical_set(self):
        r = self.record();a = np.ones(len(r['q']));a[[2, 9, 34, 65]] = 0
        chosen = select_cloud_aware(r, 3, FixedSnapshot(a), 1)
        f = chosen['eligible']
        np.testing.assert_allclose(chosen['D_norm'], normalized(r['D'], f), equal_nan=True)
        np.testing.assert_allclose(chosen['E_norm'], normalized(r['E'], f), equal_nan=True)
        self.assertLessEqual(chosen['S'][chosen['selected']], chosen['S'][f].min()+1e-10)

    def test_infeasible_clear_points_cannot_override_blocked_feasible(self):
        r = self.record(950.)
        self.assertTrue(r['feasible'].any());self.assertFalse(r['feasible'][0])
        chosen = select_cloud_aware(r, 1, FixedSnapshot(np.ones(r['feasible'].sum())))
        self.assertEqual(chosen['selection_mode'], 'FALLBACK_ALL')
        self.assertTrue(r['feasible'][chosen['selected']])
        self.assertTrue(np.all(chosen['candidate_blockage'][~r['feasible']] == 255))

    def test_no_feasible_energy_stops_without_sampling(self):
        class NoSampling:
            def sample(self, q):
                raise AssertionError('No feasible candidates to sample')
        for alg in range(4):
            result = select_cloud_aware(self.record(1.), alg, NoSampling())
            self.assertIsNone(result['selected'])

    def test_snapshot_projection_current_time_and_threshold_equality(self):
        a = np.zeros((50, 400));a[25, 26] = .1
        snapshot = CloudSnapshot(a, 8., self.c)
        # Center projects to center; wind shift5*8m gives x1040, column26.
        np.testing.assert_array_equal(snapshot.sample(np.array([[1000., 1000.]])), [.1])
        r = lce_candidates(np.array([1000., 1000.]), 240000., 0., self.c, self.lce, self.vme)
        selected = select_cloud_aware(r, 1, snapshot)
        self.assertEqual(selected['candidate_blockage'][0], 1)
        self.assertNotEqual(selected['selected'], 0)
        with self.assertRaises(ValueError):snapshot.sample(np.array([[-1., 0.]]))

    def test_snapshot_domain_never_wraps_and_unknown_rejected(self):
        with self.assertRaises(ValueError):SavedCloud(np.full((50, 400), np.nan), self.c)
        with self.assertRaises(ValueError):CloudSnapshot(np.zeros((50, 50)), 9999, self.c).sample(np.array([[1000., 1000.]]))
        with self.assertRaises(ValueError):select_cloud_aware(self.record(), 1, FixedSnapshot(np.full(82, np.nan)))

    def test_every_slot_invariant_determinism_no_future_requests(self):
        a = np.tile(np.where(np.arange(400) % 4 < 2, .2, 0.), (50, 1))
        c = replace(self.c, energy_j=12000.)
        provider = SavedCloud(a, c)
        missions, lce, _ = simulate_cloud_aware(provider, c)
        expected_times = [k*c.dt_s for m in missions for k in range(len(m['records']))]
        self.assertEqual(provider.requested_times, expected_times)
        again, _, _ = simulate_cloud_aware(SavedCloud(a, c), c)
        for alg, (m, repeat) in enumerate(zip(missions, again)):
            np.testing.assert_array_equal([s['q'] for s in m['states']], [s['q'] for s in repeat['states']])
            for k, r in enumerate(m['records']):
                j = r['selected']
                if j is None:continue
                if alg and r['clear_feasible'].any():self.assertEqual(r['candidate_blockage'][j], 0)
                self.assertTrue(r['feasible'][j])
                self.assertLessEqual(r['d'][j], c.vmax_m_s*c.dt_s+1e-9)
                self.assertAlmostEqual(m['states'][k]['remaining']-m['states'][k+1]['remaining'], r['E'][j])
        paths = [[s['q'].copy() for s in m['states']] for m in missions]
        finish_communication(missions, a, c, lce)
        for i, m in enumerate(missions):np.testing.assert_array_equal(paths[i], [s['q'] for s in m['states']])

    def test_all_clear_recovers_previous_LCE_paths_and_lambda_zero_DG(self):
        from src.uav_lce_comparison import simulate_lce
        c = replace(self.c, energy_j=8000., lambda_energy=0.)
        missions, _, _ = simulate_cloud_aware(SavedCloud(np.zeros((50, 400)), c), c)
        old, _, _ = simulate_lce(c)
        for new, prior in zip(missions, old):
            np.testing.assert_array_equal([s['q'] for s in new['states']], [s['q'] for s in prior['states']])
        np.testing.assert_array_equal([s['q'] for s in missions[1]['states']], [s['q'] for s in missions[3]['states']])


if __name__ == '__main__':
    unittest.main()
