"""Temporary fixtures exercise the publication path. Never a weather study."""
from tempfile import TemporaryDirectory
import unittest
import csv
from pathlib import Path
from unittest.mock import patch
import numpy as np
from PIL import Image
from cpu_benchmark import report as rep
from cpu_benchmark.preflight import METHODS,COVERAGES
from hap_benchmark.io import read

def fixture(folder):
    tape=folder/'test.npy'
    rng=np.random.default_rng(177)
    np.save(tape,(rng.random((11,50,50))<.6).astype(np.uint8))
    data=[]
    profiles=[]
    for i,method in enumerate(METHODS):
        traj=folder/(method+'.npz')
        np.savez_compressed(traj,q=np.cumsum(rng.normal(70,70,(11,2)),axis=0)+300,
                            latency_ns=np.arange(10)+1000000)
        raw=folder/(method+'.csv')
        raw.write_text('latency_ns\n'+'\n'.join(str((j+1)*(i+1)**3*1000000) for j in range(12)))
        for e in range(1,21):
            for c in COVERAGES:
                row=dict(method=method,env_index=e,coverage_pct=c)
                data.append(dict(row,key_gbit=10-c/10+i*.3+e/100,clear_s=10-c/10,duration_s=10,
                    energy_j=1289+i*3,peak_rss_bytes=10**7,trajectory_path=str(traj),tape_path=str(tape)))
                profiles.append(dict(row,raw_path=str(raw),corpus_id=f'test-{e}-{c}',peak_rss_bytes=12345))
    return data,profiles

class Reports(unittest.TestCase):
    def test_panel(self):
        with TemporaryDirectory() as tmp:
            folder=Path(tmp)
            data,prof=fixture(folder)
            result=rep.report(folder,data,prof)
            d=folder/result['path']
            self.assertEqual(len(read(d)['figures']),7)
            for png in (d.parent/'figures').glob('*.png'):
                with Image.open(png) as src:
                    self.assertEqual(src.size[0],2070)
                    self.assertAlmostEqual(src.info['dpi'][0],600,places=1)
                self.assertTrue(png.with_suffix('.pdf').is_file())
            with (d.parent/'paired_key.csv').open() as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),20)
            for row in rows:
                self.assertAlmostEqual(float(row['mean']),.3*(1-METHODS.index(row['comparator'])),places=10)
            self.assertEqual(rep.analyze_rows(data[:-1],draws=20)['status'],'partial')
            with self.assertRaises(ValueError):
                rep.report(folder,data,prof[:-1])
            with self.assertRaises(ValueError):
                rep.analyze_rows(data+[data[1]])
            self.assertIn('CEM-MPC',(d.parent/'report.md').read_text(encoding='utf-8'))
