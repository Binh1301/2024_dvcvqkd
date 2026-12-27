import unittest
import tempfile
import pickle
from pathlib import Path
import numpy as np
from cpu_benchmark.preflight import allocate, token, METHODS
from cpu_benchmark.missions import schedule
from cpu_benchmark.monitor import eta
from cpu_benchmark.planners import make
from hap_benchmark.runner import run_mission
from hap_benchmark.io import digest

class TestProtocol(unittest.TestCase):
    def setUp(self):
        self.reg=dict(roles={'dev':[dict(index=i+1,weather_seed=i+701,weather_root=f'dev{i}') for i in range(8)]})
        self.manifest=allocate(self.reg,set())
    def test_distinct_paired(self):
        rows=schedule('evaluation',self.manifest)
        self.assertEqual(len(rows),400)
        self.assertEqual(len({x['rng_seed'] for x in rows}),400)
        self.assertEqual(len({x['weather_root'] for x in rows}),20)
        self.assertEqual(len(schedule('pilot',self.manifest)),10)
        for i in range(0,400,5):
            self.assertEqual({r['method'] for r in rows[i:i+5]},set(METHODS))
            self.assertEqual(len({(r['weather_root'],r['coverage_pct']) for r in rows[i:i+5]}),1)
    def test_denied_hash(self):
        seed=self.manifest['roles']['evaluation'][3]['weather_seed']
        revised=allocate(self.reg,{token(seed)})
        self.assertNotIn(seed,[r['weather_seed'] for r in revised['roles']['evaluation']])
        self.assertEqual(revised['collisions_skipped'],1)
    def test_eta(self):
        rows=[dict(method=m,elapsed_s=i+1) for i,m in enumerate(METHODS)]
        self.assertIsNone(eta(rows[:-1],[],2)['eta_remaining_s'])
        self.assertEqual(eta(rows,[],2)['eta_remaining_s'],600)
        self.assertEqual(eta(rows,[rows[1]],2)['eta_remaining_s'],599)
    def test_resume_no_fresh_experiment(self):
        tape=np.zeros((3001,50,50),np.uint8)
        stats=dict(ubar=.78,ebar=143.)
        with tempfile.TemporaryDirectory() as tmp:
            for method in METHODS:
                row=next(x for x in schedule('pilot',self.manifest) if x['method']==method)
                row.update(protocol_id='test-only',scenario_id='synthetic')
                def run(phase,n):
                    r=run_mission(Path(tmp),phase,row,make(method,51,stats),tape,max_new_steps=n)
                    self.assertEqual(r['status'],'partial')
                    with open(r['checkpoint'],'rb') as f:
                        return pickle.load(f)
                run('part',1)
                a=run('part',1)
                b=run('ref',2)
                self.assertEqual(a['environment'],b['environment'])
                self.assertEqual(digest(a['policy']),digest(b['policy']))
                for left,right in zip(a['decisions'],b['decisions']):
                    left.pop('latency_ns')
                    right.pop('latency_ns')
                    self.assertEqual(left,right)
