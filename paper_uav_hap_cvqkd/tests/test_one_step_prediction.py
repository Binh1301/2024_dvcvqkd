import unittest
from dataclasses import replace
import numpy as np

from src.uav_algorithm_animation import DemoConfig,candidates,minimum_power_speed,power
from src.uav_cloud_aware import (BinaryCloudSnapshot,BinaryCloudSequence,FiveGreedyProtocol,
    select_cloud_aware,simulate_five_greedy,finish_five_greedy,fixed_references)


class OneStepPredictionTests(unittest.TestCase):
    def setUp(self):
        self.c=replace(DemoConfig(),energy_j=6500.,initial_xy=(285.,1000.))
        self.p=FiveGreedyProtocol(mission_slots=10)
        self.mask=np.zeros((50,50),np.uint8);self.mask[:,9:]=1

    def cloud(self,masks=None):
        if masks is None:masks=np.repeat(self.mask[None],11,axis=0)
        return BinaryCloudSequence(masks,np.ones_like(masks,dtype=float)*.2,self.c)

    def test_physical_velocity_fractional_pixel_and_horizon(self):
        current=BinaryCloudSnapshot(self.mask,np.zeros((50,50)),17.,self.c)
        pred=current.predict_one_step()
        self.assertEqual(pred.displacement_m,(-5.,0.))
        self.assertEqual(pred.displacement_cells,(-.125,0.))
        self.assertEqual(pred.source_time_s,17.);self.assertEqual(pred.time_s,18.)
        self.assertEqual(pred.horizon_s,1.)
        self.assertFalse(hasattr(pred,'predict_one_step'))
        self.assertIs(pred.mask,self.mask)

    def test_subpixel_boundary_moves_left_and_ray_projection_first(self):
        pred=BinaryCloudSnapshot(self.mask,np.zeros((50,50)),0.,self.c).predict_one_step()
        # Ray screen boundary360m moves to355m. Invert the existing HAP-ray geometry.
        screen=np.array([[354.99,1000.],[355.01,1000.]])
        alpha=1/19;positions=(screen-alpha*np.array(self.c.center_xy))/(1-alpha)
        np.testing.assert_array_equal(pred.sample_blockage(positions),[0,1])
        current=BinaryCloudSnapshot(self.mask,np.zeros((50,50)),0.,self.c)
        np.testing.assert_array_equal(current.sample_blockage(positions),[0,0])

    def test_translation_preserves_area_shapes_and_matches_refined_grid(self):
        c=replace(self.c,cloud_screen_altitude_m=self.c.uav_altitude_m)
        rng=np.random.default_rng(7);mask=rng.integers(0,2,(50,50),dtype=np.uint8);before=mask.copy()
        fine=np.repeat(np.repeat(mask,8,axis=0),8,axis=1)
        translated=np.roll(fine,-1,axis=1)
        yy,xx=np.meshgrid((np.arange(400)+.5)*5,(np.arange(400)+.5)*5,indexing='ij')
        q=np.column_stack((xx.ravel(),yy.ravel()))
        pred=BinaryCloudSnapshot(mask,np.zeros_like(mask,float),0,c).predict_one_step()
        observed=pred.sample_blockage(q).reshape(400,400)
        np.testing.assert_array_equal(observed,translated)
        self.assertEqual(float(observed.mean()),float(mask.mean()))
        np.testing.assert_array_equal(mask,before)

    def test_periodic_boundary_matches_original_cloud_boundary_condition(self):
        c=replace(self.c,cloud_screen_altitude_m=self.c.uav_altitude_m)
        mask=np.zeros((50,50),np.uint8);mask[:,0]=1
        pred=BinaryCloudSnapshot(mask,np.zeros_like(mask,float),0,c).predict_one_step()
        np.testing.assert_array_equal(pred.sample_blockage(np.array([[1994.,100.],[1996.,100.],[1.,100.]])),[0,1,1])

    def test_all_82_current_clear_still_rejects_predicted_blocked_distance_best(self):
        r=candidates(np.array(self.c.initial_xy),self.c.energy_j,0.,self.c,minimum_power_speed(self.c))
        current=self.cloud().snapshot(0.)
        self.assertEqual(len(r['q']),82);self.assertTrue(r['feasible'].all())
        np.testing.assert_array_equal(current.sample_blockage(r['q']),np.zeros(82,np.uint8))
        old=select_cloud_aware(r,1,current,references=fixed_references(self.c))
        new=select_cloud_aware(r,1,current,references=fixed_references(self.c),prediction=current.predict_one_step())
        self.assertNotEqual(old['selected'],new['selected'])
        self.assertEqual(new['candidate_predicted_blockage'][old['selected']],1)
        self.assertEqual(new['candidate_predicted_blockage'][new['selected']],0)
        self.assertTrue(new['cloud_changed_choice'])

    def test_all_moving_policies_use_predicted_clear_filter(self):
        missions=simulate_five_greedy(self.cloud(),self.c,self.p,one_step_prediction=True)
        for alg,m in enumerate(missions):
            for r in m['records']:
                j=r['selected']
                if alg and j is not None and r['clear_feasible'].any():
                    self.assertEqual(r['candidate_predicted_blockage'][j],0)

    def test_all_predicted_blocked_fallback_keeps_actions(self):
        cloud=self.cloud(np.ones((11,50,50),np.uint8))
        missions=simulate_five_greedy(cloud,self.c,self.p,one_step_prediction=True)
        for m in missions[1:]:
            self.assertGreater(len(m['states']),1)
            self.assertEqual(m['records'][0]['selection_mode'],'FALLBACK_ALL')
            np.testing.assert_array_equal(m['records'][0]['eligible'],m['records'][0]['feasible'])

    def test_stationary_unchanged_even_when_prediction_blocks_hover(self):
        masks=np.zeros((11,50,50),np.uint8);masks[:, :,8:]=1
        cloud=self.cloud(masks)
        a=simulate_five_greedy(cloud,self.c,self.p,one_step_prediction=True)[0]
        b=simulate_five_greedy(cloud,self.c,self.p)[0]
        np.testing.assert_array_equal([s['q'] for s in a['states']],[s['q'] for s in b['states']])
        np.testing.assert_array_equal([s['remaining'] for s in a['states']],[s['remaining'] for s in b['states']])

    def test_speed_energy_and_objectives_unchanged(self):
        missions=simulate_five_greedy(self.cloud(),self.c,self.p,one_step_prediction=True)
        refs=fixed_references(self.c)
        for m in missions:
            for k,s in enumerate(m['states'][1:]):
                before=m['states'][k];speed=np.linalg.norm(s['q']-before['q'])/self.c.dt_s
                self.assertLessEqual(speed,self.c.vmax_m_s+1e-9)
                self.assertAlmostEqual(s['energy'],float(power(speed))*self.c.dt_s)
                self.assertAlmostEqual(before['remaining']-s['remaining'],s['energy'])
                self.assertGreaterEqual(s['remaining'],0.)
                r=m['records'][k]
                np.testing.assert_array_equal(r['D_norm'],r['D']/refs[0])
                np.testing.assert_array_equal(r['E_norm'],r['E']/refs[1])

    def test_actual_arrival_uses_saved_future_field_not_prediction(self):
        masks=np.zeros((11,50,50),np.uint8);masks[1:]=1
        cloud=self.cloud(masks)
        missions=simulate_five_greedy(cloud,self.c,self.p,one_step_prediction=True)
        finish_five_greedy(missions,cloud,self.c)
        for m in missions:
            self.assertEqual(m['records'][0]['candidate_predicted_blockage'][m['records'][0]['selected']],0)
            self.assertEqual(m['states'][1]['actual_link_blocked'],1)
            self.assertEqual(m['summary']['p_actual_blocked_given_predicted_clear'],1.)

    def test_no_future_queries_shared_immutable_realization_and_replay(self):
        cloud=self.cloud();before=cloud.masks.copy()
        first=simulate_five_greedy(cloud,self.c,self.p,one_step_prediction=True)
        expected=[r['decision_slot']*self.c.dt_s for m in first for r in m['records']]
        self.assertEqual(cloud.requested_times,expected)
        second=simulate_five_greedy(cloud,self.c,self.p,one_step_prediction=True)
        for a,b in zip(first,second):
            np.testing.assert_array_equal([s['q'] for s in a['states']],[s['q'] for s in b['states']])
        np.testing.assert_array_equal(before,cloud.masks)

    def test_future_field_mutation_does_not_change_first_prediction_or_action(self):
        a=np.repeat(self.mask[None],11,axis=0);b=a.copy();b[1:]=1-b[1:]
        first=simulate_five_greedy(self.cloud(a),self.c,self.p,one_step_prediction=True)
        second=simulate_five_greedy(self.cloud(b),self.c,self.p,one_step_prediction=True)
        for m,n in zip(first,second):
            np.testing.assert_array_equal(m['states'][1]['q'],n['states'][1]['q'])
            np.testing.assert_array_equal(m['records'][0]['candidate_predicted_blockage'],n['records'][0]['candidate_predicted_blockage'])

    def test_invalid_candidate_and_unresolved_prediction_rejected(self):
        current=self.cloud().snapshot(0);pred=current.predict_one_step()
        with self.assertRaises(ValueError):pred.sample_blockage(np.array([[-1.,0.]]))
        class Unknown:
            def sample_blockage(self,q):return np.full(len(q),255)
        r=candidates(np.array(self.c.initial_xy),self.c.energy_j,0.,self.c,minimum_power_speed(self.c))
        with self.assertRaises(ValueError):select_cloud_aware(r,1,current,references=fixed_references(self.c),prediction=Unknown())

    def test_future_frame_or_wrong_horizon_cannot_enter_selection(self):
        cloud=self.cloud();current=cloud.snapshot(0.)
        r=candidates(np.array(self.c.initial_xy),self.c.energy_j,0.,self.c,minimum_power_speed(self.c))
        with self.assertRaises(ValueError):
            select_cloud_aware(r,1,current,references=fixed_references(self.c),prediction=cloud.snapshot(1.))
        pred=current.predict_one_step();pred.horizon_s=2.
        with self.assertRaises(ValueError):
            select_cloud_aware(r,1,current,references=fixed_references(self.c),prediction=pred)


if __name__=='__main__':unittest.main()
