"""Tiny artificial boundary cases. They do not measure controller execution time."""
import unittest
import timing as t
from test_study import fixture


class TimingTests(unittest.TestCase):
    def setUp(self):
        self.mission=fixture()[0]
        self.rows=[dict(self.mission,slot=str(i+1),latency_ns=str(n),mode='fixed_work',fallback=str(i))
                   for i,n in enumerate([10000000,1000000001])]
    def test_boundaries(self):
        g=t.validate_and_collect([self.mission],self.rows,1.)
        stats=list(t.summarize(g))
        self.assertEqual(len(stats),2)
        for z in stats:
            self.assertEqual(z['misses_10ms'],1)
            self.assertEqual(z['miss_rate_1000ms'],.5)
            self.assertEqual(z['fallback_rate'],.5)
            self.assertAlmostEqual(z['p99_ms'],990.10000099)
    def test_duplicate_gap_and_other_mode(self):
        for rows in (self.rows[:1],self.rows+[self.rows[0]],[dict(self.rows[0],mode='replay'),self.rows[1]],
                     [dict(self.rows[0],slot='0'),self.rows[1]],[self.rows[0],dict(self.rows[1],rep_id='x')]):
            with self.assertRaises(ValueError):
                t.validate_and_collect([self.mission],rows,1.)
    def test_no_actions(self):
        m=dict(self.mission,duration_s='0',energy_j='0',key_gbit='0',clear_s='0')
        y=list(t.summarize(t.validate_and_collect([m],[],1.)))[0]
        self.assertEqual(y['calls'],0)
        self.assertEqual(y['p99_ms'],'NA')
    def test_pool_percentiles(self):
        b=dict(self.mission,duration_s='1',env_index='2')
        g=t.validate_and_collect([self.mission,b],self.rows+[dict(self.rows[0],env_index='2')],1.)
        s=list(t.summarize(g))[0]
        self.assertAlmostEqual(s['p99_ms'],980.20000098)
        self.assertEqual(s['missions_with_miss_1000ms'],1)
if __name__=='__main__':
    unittest.main()

