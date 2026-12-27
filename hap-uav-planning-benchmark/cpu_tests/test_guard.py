"""Independent CPU protocol and restart gates, using isolated dummy files only."""
import os
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
from filelock import FileLock
from hap_benchmark.io import atomic_json,read
from cpu_benchmark import preflight,confirmation,monitor,controller,storage

class Guard(unittest.TestCase):
    def test_evaluation_is_closed_before_freeze(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(preflight,'OUT',Path(temp)),patch.object(preflight,'build') as generate:
            entry={'index':1,'weather_root':'fixture','weather_seed':17}
            manifest={'roles':{'evaluation':[entry]}}
            atomic_json(Path(temp)/'seed_manifest.json',manifest)
            with self.assertRaises(ValueError):
                preflight.weather('evaluation',entry,manifest,None)
            with self.assertRaises(ValueError):
                preflight.weather('evaluation',dict(entry,index=2),manifest,None)
            generate.assert_not_called()
            with self.assertRaises(ValueError):
                confirmation.freeze({},manifest,{},[])
    def test_adopt_running_mission(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)
            watcher=controller.Adopted(path)
            with FileLock(str(path/'mission.lock')):
                self.assertIsNone(watcher.poll())
            self.assertEqual(watcher.poll(),1)
            atomic_json(path/'receipt.json',dict())
            self.assertEqual(watcher.poll(),0)
    def test_transient_replace_retries_identical_bytes(self):
        exc=PermissionError('sharing conflict')
        exc.winerror=5
        with patch.object(os,'replace',side_effect=[exc,None]) as attempt:
            storage.RetryingOS().replace('same.temp','destination')
            self.assertEqual(attempt.call_count,2)
            self.assertEqual(attempt.call_args_list[0],attempt.call_args_list[1])
    def test_schedule_integrity(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'sample'
            f.write_bytes(b'sample')
            self.assertEqual(monitor.shared_read(f),b'sample')
            with patch.object(confirmation,'OUT',Path(d)):
                atomic_json(Path(d)/'pilot_progress.json',dict(host=dict(cpu_pct=20,ram_used_bytes=1234,
                    ram_total_bytes=9999),time_vn='fixture',estimated_completion_vn='fixture',eta_remaining_s=200,workers=8))
                confirmation.pilot_report([dict(method=m,coverage_pct=p,key_gbit=1,elapsed_s=11)
                    for m in preflight.METHODS for p in [20,60]])
                self.assertGreater(len((Path(d)/'PILOT_REPORT_VI.md').read_text(encoding='utf-8').splitlines()),8)
