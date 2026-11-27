import unittest
from dataclasses import replace
import numpy as np
from scipy.optimize import linprog
from src.uav_algorithm_animation import DemoConfig,power,normalized,cloud_intersection
from src.uav_lce_comparison import (RotaryWingLCE,power_derivative,simulate_lce,
    profile_clear_time,evaluate_lce_communication,lce_candidates,channel_inputs)


class LCEComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=DemoConfig();cls.missions,cls.lce,cls.vme=simulate_lce(cls.c)

    def test_analytic_derivative_matches_power(self):
        for v in [1.,4.,10.,20.,34.]:
            numerical=float((power(v+1e-4)-power(v-1e-4))/2e-4)
            self.assertAlmostEqual(float(power_derivative(v)),numerical,places=6)

    def test_tangent_and_continuous_join(self):
        t=self.lce.tangent
        self.assertGreater(t,0);self.assertLess(t,35)
        self.assertAlmostEqual(float(power_derivative(t)),self.lce.slope,places=9)
        self.assertAlmostEqual(float(self.lce.average_power(t)),float(power(t)),places=9)

    def test_convex_lower_support_and_nonmonotonicity(self):
        v=np.linspace(0,35,20001);p=self.lce.average_power(v)
        self.assertLessEqual(float(np.max(p-power(v))),1e-9)
        self.assertGreaterEqual(float(np.min(np.diff(np.diff(p)/np.diff(v)))),-1e-7)
        self.assertLess(float(self.lce.energy(8.75,1)),float(power(8.75)))
        self.assertGreater(float(self.lce.energy(0,1)),float(self.lce.energy(self.vme,1)))

    def test_LCE_matches_independent_speed_mixture_linear_programs(self):
        targets=[0.,2.,8.75,self.lce.tangent,17.5,self.vme,35.]
        grid=np.unique(np.r_[np.linspace(0,35,5001),targets,self.lce.tangent])
        constraints=np.vstack([np.ones(len(grid)),grid])
        for v in targets:
            lp=linprog(power(grid),A_eq=constraints,b_eq=[1.,v],bounds=(0,None),method='highs')
            self.assertTrue(lp.success,lp.message)
            self.assertAlmostEqual(float(lp.fun),float(self.lce.average_power(v)),places=5)

    def test_profile_attains_E_min_and_endpoint(self):
        for dt in [.5,1.,2.]:
            for speed in [0.,2.,8.75,self.lce.tangent,self.vme,35.]:
                d=speed*dt;hover,flight,v=self.lce.profile(d,dt)
                self.assertAlmostEqual(hover+flight,dt)
                self.assertAlmostEqual(flight*v,d)
                self.assertLessEqual(v,35+1e-9)
                self.assertAlmostEqual(hover*float(power(0))+flight*float(power(v)),float(self.lce.energy(d,dt)),places=7)

    def test_invalid_domain_is_rejected(self):
        for v in [-1,np.nan,np.inf,36]:
            with self.assertRaises(ValueError):self.lce.average_power(v)
        with self.assertRaises(ValueError):self.lce.energy(1,0)
        with self.assertRaises(ValueError):RotaryWingLCE(0)
        with self.assertRaises(ValueError):simulate_lce(replace(self.c,lambda_energy=-1))

    def test_selected_costs_use_true_LCE_and_feasible_normalization(self):
        for alg,mission in enumerate(self.missions):
            for k,r in enumerate(mission['records'][:-1]):
                np.testing.assert_allclose(r['E'],self.lce.energy(r['d'],1),rtol=0,atol=1e-9)
                f=r['feasible'];j=r['selected'];self.assertTrue(f[j])
                np.testing.assert_allclose(r['D_norm'],normalized(r['D'],f),equal_nan=True)
                np.testing.assert_allclose(r['E_norm'],normalized(r['E'],f),equal_nan=True)
                if alg:
                    values=r[['D','E','S'][alg-1]]
                    self.assertAlmostEqual(float(values[j]),float(values[f].min()),places=7)

    def test_energy_budget_and_movement_all_slots(self):
        for mission in self.missions:
            for a,b in zip(mission['states'][:-1],mission['states'][1:]):
                distance=float(np.linalg.norm(b['q']-a['q']))
                self.assertLessEqual(distance,35+1e-9)
                self.assertTrue(np.all((b['q']>=0)&(b['q']<=2000)))
                self.assertAlmostEqual(a['remaining']-b['remaining'],float(self.lce.energy(distance,1)),places=7)
                self.assertGreaterEqual(b['remaining'],0)
            self.assertIsNone(mission['records'][-1]['selected'])

    def test_stationary_hover_is_positive_and_position_constant(self):
        m=self.missions[0]
        for s in m['states']:np.testing.assert_array_equal(s['q'],self.c.initial_xy)
        self.assertEqual(len(m['states'])-1,int(self.c.energy_j//float(power(0))))

    def test_lambda_zero_reduces_combined_to_distance_greedy(self):
        missions,_,_=simulate_lce(replace(self.c,lambda_energy=0))
        np.testing.assert_allclose([s['q'] for s in missions[1]['states']],
                                   [s['q'] for s in missions[3]['states']],atol=1e-9)

    def test_replay_is_deterministic(self):
        again,_,_=simulate_lce(self.c)
        for a,b in zip(self.missions,again):
            np.testing.assert_array_equal([s['q'] for s in a['states']],[s['q'] for s in b['states']])

    def test_hover_fly_communication_matches_independent_dense_time_samples(self):
        q0=np.array([26.25,1000.]);q1=q0+np.array([8.75,0.])
        cloud=np.zeros((50,400),np.uint8);cloud[:,2]=1
        exact=profile_clear_time(q0,q1,0,cloud,self.c,self.lce)
        hover,flight,_=self.lce.profile(8.75,1)
        ts=(np.arange(100000)+.5)/100000
        progress=np.clip((ts-hover)/flight,0,1)
        positions=q0[None,:]+progress[:,None]*(q1-q0)[None,:]
        factor=(self.c.cloud_screen_altitude_m-self.c.uav_altitude_m)/(self.c.hap_altitude_m-self.c.uav_altitude_m)
        screen=positions+factor*(np.array(self.c.center_xy)-positions);screen[:,0]+=5*ts
        indices=np.floor(screen/40).astype(int)
        sampled=float(np.mean(cloud[indices[:,1],indices[:,0]]==0))
        self.assertLess(abs(exact-sampled),2e-5)

    def test_channel_inputs_no_fabricated_QKD_pdf_or_key(self):
        fields=dict(clwc_g_m3=np.zeros((50,400)),attenuation_db=np.zeros((50,400)),physical_transmittance=np.ones((50,400)))
        row=channel_inputs(np.array([300.,400.]),0,fields,self.c)
        self.assertEqual(row['cloud_transmittance'],1.)
        self.assertFalse(row['cloud_blocked'])
        self.assertEqual(row['finite_size_key_bits'],'')
        self.assertEqual(row['clear_channel_pdf'],'')
        self.assertGreater(row['link_distance_m'],19000)

    def test_postprocess_never_changes_positions(self):
        before=[[s['q'].copy() for s in m['states']] for m in self.missions]
        evaluate_lce_communication(self.missions,np.zeros((50,400),np.uint8),self.c,self.lce)
        for q,m in zip(before,self.missions):
            np.testing.assert_array_equal(q,[s['q'] for s in m['states']])
            self.assertAlmostEqual(m['summary']['unblocked_time_s'],len(m['states'])-1)


if __name__=='__main__':unittest.main()
