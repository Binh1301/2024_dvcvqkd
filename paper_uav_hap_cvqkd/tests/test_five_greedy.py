import unittest
from dataclasses import replace
import numpy as np

from src.uav_algorithm_animation import DemoConfig, candidates, minimum_power_speed, power
from src.uav_cloud_aware import (BinaryCloudSequence, FiveGreedyProtocol, adaptive_lambda,
    fixed_references, select_cloud_aware, simulate_five_greedy, finish_five_greedy, fixed_choice)
from src.ibrahim_cloud import CloudConfig, gaussian_sequence_diagnostics


class VectorSnapshot:
    def __init__(self, mask):
        self.mask = np.asarray(mask)

    def sample(self, q):
        return np.zeros(len(q))  # Binary mask, not attenuation, controls classification.

    def sample_blockage(self, q):
        return self.mask


class FiveGreedyTests(unittest.TestCase):
    def setUp(self):
        self.c = replace(DemoConfig(), energy_j=6500.)
        self.protocol = FiveGreedyProtocol(mission_slots=10)
        self.refs = fixed_references(self.c)

    def cloud(self, masks=None):
        if masks is None:
            masks = np.zeros((11, 50, 50), np.uint8)
        return BinaryCloudSequence(masks, np.ones_like(masks, dtype=float)*.5, self.c)

    def record(self):
        return candidates(np.array(self.c.initial_xy), self.c.energy_j, 0., self.c,
                          minimum_power_speed(self.c))

    def test_clear_first_overrides_all_four_moving_objectives(self):
        for alg in range(1, 5):
            r = self.record()
            mask = np.ones(len(r['q']), np.uint8)
            mask[3] = 0
            result = select_cloud_aware(r, alg, VectorSnapshot(mask), references=self.refs)
            self.assertEqual(result['selected'], 3)
            self.assertEqual(result['eligible'].sum(), 1)

    def test_blocked_fallback_and_stationary_exemption(self):
        for alg in range(5):
            r = self.record()
            result = select_cloud_aware(r, alg, VectorSnapshot(np.ones(len(r['q']))), references=self.refs)
            self.assertIsNotNone(result['selected'])
            self.assertEqual(result['candidate_blockage'][result['selected']], 1)
            if alg:
                self.assertEqual(result['selection_mode'], 'FALLBACK_ALL')
                np.testing.assert_array_equal(result['eligible'], r['feasible'])
            else:
                self.assertEqual(result['selected'], 0)

    def test_fixed_normalization_independent_of_clear_set(self):
        r = self.record()
        for ids in ([3], [1, 3, 5, 7], list(range(82))):
            mask = np.ones(82, np.uint8); mask[ids] = 0
            result = select_cloud_aware(r, 3, VectorSnapshot(mask), 3., references=self.refs)
            np.testing.assert_array_equal(result['D_norm'], r['D']/self.refs[0])
            np.testing.assert_array_equal(result['E_norm'], r['E']/self.refs[1])
            np.testing.assert_allclose(result['S'], r['D']/self.refs[0]+3*r['E']/self.refs[1])

    def test_independent_objective_oracle(self):
        r = self.record();mask = (np.arange(82)%3 == 0).astype(np.uint8)
        for alg in range(1, 5):
            result = select_cloud_aware(r, alg, VectorSnapshot(mask), 1., references=self.refs)
            eligible = np.flatnonzero(r['feasible'] & (mask == 0))
            costs = r['D'] if alg == 1 else r['E'] if alg == 2 else r['D']/self.refs[0]+r['E']/self.refs[1]
            self.assertLessEqual(costs[result['selected']], min(costs[eligible])+1e-10)

    def test_tie_break_energy_then_center_then_index(self):
        r = dict(E=np.array([9., 9., 10., 9.]), D=np.array([3., 2., 0., 2.]), S=np.zeros(4))
        self.assertEqual(fixed_choice(r, 2, np.ones(4, bool)), 1)
        self.assertEqual(fixed_choice(r, 3, np.ones(4, bool)), 2)

    def test_lambda_at_requested_energy_fractions(self):
        self.assertEqual([adaptive_lambda(r*100, 100) for r in [1, .5, .2, .1, .05, 0]],
                         [1., 2., 5., 10., 10., 10.])
        self.assertAlmostEqual(adaptive_lambda(5, 100, .3), 3.)
        self.assertEqual(adaptive_lambda(30, 100, 3.), 10.)

    def test_invalid_lambda_energy_and_protocol_rejected(self):
        for args in [(-1, 100), (101, 100), (0, 0), (1, 100, -1), (np.nan, 100)]:
            with self.assertRaises(ValueError): adaptive_lambda(*args)
        for kwargs in [dict(mission_slots=0), dict(lambda0=-1), dict(lambda_edg=np.nan)]:
            with self.assertRaises(ValueError): FiveGreedyProtocol(**kwargs)

    def test_speed_energy_update_no_double_charge(self):
        missions = simulate_five_greedy(self.cloud(), self.c, self.protocol)
        for m in missions:
            states = m['states'];spent = 0.
            for previous, current in zip(states[:-1], states[1:]):
                speed = np.linalg.norm(current['q']-previous['q'])/self.c.dt_s
                self.assertLessEqual(speed, self.c.vmax_m_s+1e-9)
                self.assertTrue(np.all((current['q'] >= 0) & (current['q'] <= self.c.side_m)))
                self.assertAlmostEqual(current['energy'], float(power(speed))*self.c.dt_s)
                self.assertAlmostEqual(previous['remaining']-current['remaining'], current['energy'])
                spent += current['energy']
            self.assertLessEqual(spent, self.c.energy_j)
            self.assertAlmostEqual(spent+states[-1]['remaining'], self.c.energy_j)
            self.assertEqual(states[0]['energy'], 0.)
            self.assertEqual(states[0]['remaining'], self.c.energy_j)

    def test_stationary_hover_and_eg_nonzero_speed(self):
        missions = simulate_five_greedy(self.cloud(), self.c, self.protocol)
        stationary = missions[0]
        for s in stationary['states'][1:]:
            np.testing.assert_array_equal(s['q'], self.c.initial_xy)
            self.assertEqual(s['energy'], float(power(0.))*self.c.dt_s)
        self.assertEqual(len(stationary['states'])-1, int(self.c.energy_j//power(0.)))
        eg = missions[2]
        speed = np.linalg.norm(eg['states'][1]['q']-eg['states'][0]['q'])/self.c.dt_s
        self.assertAlmostEqual(speed, minimum_power_speed(self.c))
        self.assertLess(eg['states'][1]['energy'], stationary['states'][1]['energy'])

    def test_predecision_lambda_not_postdecision(self):
        m = simulate_five_greedy(self.cloud(), self.c, self.protocol)[4]
        for s, r in zip(m['states'], m['records']):
            self.assertEqual(r['rho'], s['remaining']/self.c.energy_j)
            self.assertEqual(r['lambda_energy'], adaptive_lambda(s['remaining'], self.c.energy_j))

    def test_current_snapshot_only_during_selection(self):
        cloud = self.cloud()
        missions = simulate_five_greedy(cloud, self.c, self.protocol)
        self.assertEqual(cloud.requested_times, [r['decision_slot']*self.c.dt_s for m in missions for r in m['records']])
        for m in missions:
            for r in m['records']:
                self.assertEqual(r['arrival_slot'], r['decision_slot']+1)

    def test_actual_arrival_mask_and_conditional_denominator(self):
        masks = np.zeros((11, 50, 50), np.uint8);masks[1:] = 1
        cloud = self.cloud(masks)
        missions = simulate_five_greedy(cloud, self.c, self.protocol)
        finish_five_greedy(missions, cloud, self.c)
        for m in missions:
            self.assertEqual(m['summary']['selected_clear_count'], 1)
            self.assertEqual(m['summary']['clear_to_actual_blocked_count'], 1)
            self.assertEqual(m['summary']['p_actual_blocked_given_selected_clear'], 1.)
            self.assertEqual(m['summary']['clear_slots'], 0)
            self.assertEqual(m['states'][0]['clear_total'], 0.)
            self.assertEqual(m['states'][1]['actual_link_blocked'], 1)

    def test_zero_conditional_denominator_is_undefined(self):
        cloud = self.cloud(np.ones((11, 50, 50), np.uint8))
        missions = simulate_five_greedy(cloud, self.c, self.protocol)
        finish_five_greedy(missions, cloud, self.c)
        for m in missions:
            self.assertIsNone(m['summary']['p_actual_blocked_given_selected_clear'])

    def test_horizon_and_insufficient_energy(self):
        p = FiveGreedyProtocol(mission_slots=1)
        for m in simulate_five_greedy(self.cloud(), self.c, p):
            self.assertEqual(m['termination_reason'], 'HORIZON_REACHED')
            self.assertEqual(len(m['states']), 2)
        c = replace(self.c, energy_j=1.)
        cloud = BinaryCloudSequence(np.zeros((2, 50, 50), np.uint8), np.zeros((2, 50, 50)), c)
        missions = simulate_five_greedy(cloud, c, p)
        finish_five_greedy(missions, cloud, c)
        for m in missions:
            self.assertEqual(len(m['states']), 1)
            self.assertTrue(m['termination_reason'].startswith('NO_FEASIBLE'))
            self.assertEqual(m['summary']['energy_used_j'], 0.)
            self.assertIsNone(m['summary']['actual_clear_ratio'])

    def test_same_cloud_replay_deterministic_and_immutable(self):
        rng = np.random.default_rng(2026)
        masks = rng.integers(0, 2, size=(11, 50, 50), dtype=np.uint8)
        before = masks.copy();cloud = self.cloud(masks)
        first = simulate_five_greedy(cloud, self.c, self.protocol)
        second = simulate_five_greedy(cloud, self.c, self.protocol)
        for m, n in zip(first, second):
            np.testing.assert_array_equal([s['q'] for s in m['states']], [s['q'] for s in n['states']])
        np.testing.assert_array_equal(masks, before)

    def test_unsupported_sequence_and_horizon_rejected(self):
        with self.assertRaises(ValueError): simulate_five_greedy(None, self.c, self.protocol)
        with self.assertRaises(ValueError): simulate_five_greedy(self.cloud(), self.c, FiveGreedyProtocol(mission_slots=11))

    def test_future_mutation_cannot_change_current_decisions(self):
        masks=np.zeros((11,50,50),np.uint8)
        changed=masks.copy();changed[2:]=1
        first=simulate_five_greedy(self.cloud(masks),self.c,self.protocol)
        second=simulate_five_greedy(self.cloud(changed),self.c,self.protocol)
        for m,n in zip(first,second):
            np.testing.assert_array_equal([s['q'] for s in m['states'][:3]],
                                          [s['q'] for s in n['states'][:3]])

    def test_five_panel_plot_and_lambda_history(self):
        from scripts.make_uav_cloud_aware_gif import pack_five_missions,plot_comparison,FIVE_SHORT,FIVE_COLORS
        import matplotlib.pyplot as plt
        provider=self.cloud();missions=simulate_five_greedy(provider,self.c,self.protocol)
        finish_five_greedy(missions,provider,self.c)
        T=max(len(m['states'])-1 for m in missions)
        arrays=pack_five_missions(missions,provider,self.c,T)
        fields=dict(clwc_g_m3=np.ones((11,50,50))*.1,binary=provider.masks)
        fig,update=plot_comparison(self.c,arrays,fields,FIVE_SHORT,FIVE_COLORS)
        try:
            update(0);update(T);fig.canvas.draw()
            titles=[ax.get_title() for ax in fig.axes]
            self.assertTrue(all(name in titles for name in FIVE_SHORT))
            self.assertIn('AEG energy adaptation',titles)
        finally:plt.close(fig)

    def test_reference_matches_curve_and_domain(self):
        self.assertEqual(self.refs[0], np.hypot(2000, 2000))
        self.assertGreaterEqual(self.refs[1]+1e-10, np.max(power(np.linspace(0, 35, 10001))))

    def test_cloud_diagnostics_do_not_modify_input(self):
        c = CloudConfig(p=.002, P=.05, nx=10, ny=10)
        raw = np.random.default_rng(1).normal(size=(3, 10, 10));before = raw.copy()
        rows = gaussian_sequence_diagnostics(raw, c)
        np.testing.assert_array_equal(raw, before)
        self.assertEqual(len(rows), 3)
        self.assertIsNone(rows[0]['temporal_lag1'])
        self.assertGreater(rows[1]['increment_rms'], 0.)
        constant = gaussian_sequence_diagnostics(np.ones((2, 10, 10)), c)
        self.assertIsNone(constant[1]['temporal_lag1'])


if __name__ == '__main__':
    unittest.main()
