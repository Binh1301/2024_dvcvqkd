import unittest
import numpy as np
from src.uav_algorithm_animation import (
    DemoConfig, power, minimum_power_speed, normalized, candidates, choose,
    simulate, evaluate_communication, clear_time, cloud_intersection,
)


class AnimationPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=DemoConfig()
        cls.missions,cls.vme=simulate(cls.c)

    def test_power_nonmonotonic_and_hover_nonzero(self):
        self.assertGreater(float(power(0)),0)
        self.assertLess(float(power(self.vme)),float(power(0)))
        self.assertLess(float(power(self.vme)),float(power(self.c.vmax_m_s)))
        for bad in [-1,np.nan,np.inf]:
            with self.assertRaises(ValueError):power(bad)

    def test_normalization_feasible_population_and_zero_range(self):
        f=np.array([True,False,True])
        a=normalized(np.array([2.,999.,6.]),f)
        np.testing.assert_array_equal(a[f],[0,1]);self.assertTrue(np.isnan(a[1]))
        np.testing.assert_array_equal(normalized(np.ones(3),np.ones(3,bool)),np.zeros(3))

    def test_candidates_include_interior_hover_and_feasibility(self):
        r=candidates(np.array([1.,1.]),240000,0,self.c,self.vme)
        np.testing.assert_array_equal(r['q'][0],[1,1])
        self.assertTrue(np.any((r['d']>0)&(r['d']<35)))
        self.assertTrue(np.any(~r['inside']))
        self.assertTrue(np.all(r['inside'][r['feasible']]))
        self.assertTrue(np.all(r['d'][r['feasible']]<=35+1e-9))
        self.assertGreater(r['E'][0],0)

    def test_actual_selected_objectives_not_maxima(self):
        for alg,mission in enumerate(self.missions):
            for r in mission['records'][:-1]:
                j=r['selected'];self.assertTrue(r['feasible'][j])
                if alg:
                    key=['D','E','S'][alg-1]
                    self.assertAlmostEqual(float(r[key][j]),float(r[key][r['feasible']].min()),places=7)
                else:self.assertEqual(j,0)

    def test_stationary_energy_and_no_motion(self):
        m=self.missions[0];states=m['states']
        for s in states:np.testing.assert_array_equal(s['q'],self.c.initial_xy)
        self.assertEqual(len(states)-1,int(self.c.energy_j//float(power(0))))
        self.assertAlmostEqual(self.c.energy_j-states[-1]['remaining'],(len(states)-1)*float(power(0)),places=6)

    def test_all_movement_energy_budgets_and_stopping(self):
        for alg,m in enumerate(self.missions):
            states=m['states'];consumed=0.
            for s0,s1 in zip(states[:-1],states[1:]):
                d=float(np.linalg.norm(s1['q']-s0['q']))
                self.assertLessEqual(d,35+1e-9)
                self.assertTrue(np.all((s1['q']>=0)&(s1['q']<=2000)))
                self.assertAlmostEqual(s1['energy'],float(power(d)),places=7)
                self.assertAlmostEqual(s0['remaining']-s1['remaining'],s1['energy'],places=7)
                self.assertGreaterEqual(s1['remaining'],0)
                consumed+=s1['energy']
            self.assertAlmostEqual(consumed,self.c.energy_j-states[-1]['remaining'],places=6)
            self.assertIsNone(m['records'][-1]['selected'])
            self.assertIsNone(choose(m['records'][-1],alg))

    def test_distance_reaches_center_energy_does_not_target_it(self):
        np.testing.assert_array_equal(self.missions[1]['states'][-1]['q'],self.c.center_xy)
        first=self.missions[2]['states'][1]['q']-self.c.initial_xy
        self.assertAlmostEqual(float(first[0]),self.vme,places=7)
        self.assertAlmostEqual(float(first[1]),0,places=7)

    def test_deterministic_replay(self):
        again,_=simulate(self.c)
        for a,b in zip(self.missions,again):
            np.testing.assert_array_equal([s['q'] for s in a['states']],[s['q'] for s in b['states']])

    def test_cloud_evaluation_cannot_change_selected_paths(self):
        before=[[s['q'].copy() for s in m['states']] for m in self.missions]
        evaluate_communication(self.missions,np.zeros((50,400),np.uint8),self.c)
        for q,m in zip(before,self.missions):
            np.testing.assert_array_equal(q,[s['q'] for s in m['states']])
            self.assertAlmostEqual(m['summary']['unblocked_time_s'],len(m['states'])-1)

    def test_exact_cloud_residence_partial_slot_and_intersection(self):
        q=np.array([26.25,1000.])
        np.testing.assert_allclose(cloud_intersection(q,self.c),[77.5,1000],atol=1e-12)
        cloud=np.zeros((50,400),np.uint8);cloud[:,2]=1
        self.assertAlmostEqual(clear_time(q,q,0,cloud,self.c),.5,places=10)
        self.assertAlmostEqual(clear_time(q,q,0,cloud,self.c,.25),.25,places=10)
        self.assertEqual(clear_time(q,q,0,cloud,self.c,0),0)
        self.assertEqual(clear_time(q,q,0,np.ones((50,400),np.uint8),self.c),0)


if __name__=='__main__':unittest.main()
