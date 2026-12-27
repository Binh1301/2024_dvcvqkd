"""Synthetic unit fixtures only. These are never imported by the experiment runner."""
import tempfile
import unittest
from pathlib import Path
import study as s


def fixture(name='primary'):
    out=[]
    for entry in s.matrix(name):
        e,c,a,r=(entry[x] for x in s.KEY)
        # Arbitrary dimensionless fixture values to exercise aggregation, not UAV results.
        y=(int(c)/10+int(e)+int(r)) if a!='ltr_v1' else int(c)/10+2*int(e)
        out.append(dict(entry,protocol_id='dummy',config_id=a,rep_id=a+r,
                        weather_root='root'+e,scenario_id=e+'-'+c,status='ok',
                        key_gbit=str(y),energy_j='1',duration_s='2',clear_s='1',violations='0'))
    return out


class StudyTests(unittest.TestCase):
    def setUp(self):
        self.rows=fixture()

    def test_plans(self):
        for name,n in zip(s.PROFILES,[1120,1440,1680,2160,2400],strict=True):
            self.assertEqual(len(s.complete_panel(name,fixture(name))),n)
    def test_aggregation(self):
        stats,pairs,reps=s.estimate('primary',s.complete_panel('primary',self.rows))
        self.assertEqual(len(stats),30)
        self.assertEqual(len(reps),14)
        row=next(x for x in pairs if x['comparator']=='a2c' and x['coverage']=='macro'
                 and x['reference']=='ltr_v1')
        self.assertAlmostEqual(row['delta_gbit'],8.5)
        self.assertEqual((row['wins'],row['ties'],row['losses']),(18,1,1))
        self.assertEqual(sum(isinstance(x['p_holm'],float) for x in pairs),4)
    def test_holm(self):
        vals=s.holm(dict(a=.01,b=.03,c=.031,d=.65))
        for k,v in dict(a=.04,b=.09,c=.09,d=.65).items():
            self.assertAlmostEqual(vals[k],v)
    def test_zero_yield_is_valid(self):
        for x in self.rows:
            x.update(key_gbit='0',clear_s='0')
        _,pairs,_=s.estimate('primary',s.complete_panel('primary',self.rows))
        self.assertTrue(all(x['relative_pct']=='NA' for x in pairs))
        self.assertTrue(all(x['p_holm']=='NA' for x in pairs))
    def test_no_duplicates(self):
        with self.assertRaises(ValueError):
            s.complete_panel('primary',self.rows+[self.rows[0]])
    def test_incomplete(self):
        with self.assertRaises(ValueError):
            s.complete_panel('primary',self.rows[:-1])
    def test_bad_values(self):
        for k,v in [('violations','1'),('status','crash'),('key_gbit','nan'),
                    ('key_gbit','-1'),('duration_s','0.5'),('clear_s','0'),
                    ('energy_j','inf'),('protocol_id','bad'),('config_id','mismatch'),
                    ('weather_root','other'),('scenario_id','other'),('rep_id','')]:
            with self.subTest(k=k,v=v),self.assertRaises(ValueError):
                s.complete_panel('primary',[dict(self.rows[0],**{k:v})]+self.rows[1:])
    def test_collapsed_replicates(self):
        for x in self.rows:
            if x['method']=='ppo':
                x['rep_id']='one-id'
        with self.assertRaises(ValueError):
            s.complete_panel('primary',self.rows)
    def test_reused_root(self):
        for x in self.rows:
            x['weather_root']='root1'
        with self.assertRaises(ValueError):
            s.complete_panel('primary',self.rows)
    def test_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'unit.csv'
            s.write_new(p,self.rows)
            self.assertEqual(s.read_csv(p),self.rows)
            with self.assertRaises(FileExistsError):
                s.write_new(p,self.rows)
    def test_no_tail_double_count(self):
        for L in ([0,0],[0,4,3,7],[0,0,0,0],[0,2]):
            R=[L[i]-L[i-1] for i in range(1,len(L))]
            self.assertEqual(sum(R),L[-1])
            phi=[0]+[i*.25 for i in range(1,len(L)-1)]+[0]
            shaped=[(L[-1] if i==len(L)-1 else 0)+phi[i]-phi[i-1] for i in range(1,len(L))]
            self.assertEqual(sum(shaped),L[-1])
if __name__=='__main__':
    unittest.main()
