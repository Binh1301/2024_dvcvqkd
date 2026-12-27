"""Real zero differs from missing results; planned budgets are never measured data."""
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
from hap_benchmark.io import atomic_json,read,csv_write
from hap_benchmark.reporting import write_reports,training_counts


class ReportingTests(unittest.TestCase):
    def test_partial_keeps_smoke_separate_from_main_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            run=Path(tmp)
            atomic_json(run/'training/a2c/pilot/trial/progress.json',dict(method='a2c',steps=512,elapsed_s=25,status='PAUSED'))
            atomic_json(run/'smoke_training/a2c/progress.json',dict(steps=256))
            report=write_reports(run)
            self.assertEqual(report['main_rl_steps'],512)
            self.assertEqual(report['smoke_steps'],256)
            self.assertEqual(report['evaluation_missions'],0)
            self.assertFalse(report['confirmatory'])
            text=(run/'technical_report_vi.md').read_text(encoding='utf-8')
            self.assertIn('NOT_RUN/NA',text)
            self.assertIn('chưa có kết luận',text)
            self.assertNotIn('dataframe',text)

    def test_finalization_requires_lock_and_complete_verified_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(Exception):write_reports(tmp,finalize=True)
            self.assertFalse((Path(tmp)/'artifact_manifest.json').exists())

    def test_zero_yield_is_not_missing_and_difference_direction_is_v1_minus_other(self):
        with tempfile.TemporaryDirectory() as tmp:
            run=Path(tmp)
            atomic_json(run/'analysis/status.json',dict(confirmatory=True,actual_rows=2160,timing_status='CURRENTLY_VERIFIED_PASS'))
            csv_write(run/'analysis/means.csv',[dict(method='ltr_v1',coverage='macro',mean_gbit=0),dict(method='eaceg',coverage='macro',mean_gbit=2)])
            csv_write(run/'analysis/paired.csv',[dict(reference='ltr_v1',comparator='eaceg',coverage='macro',delta_gbit=-2,ci_lo=-3,ci_hi=-1)])
            csv_write(run/'analysis/timing_summary.csv',[dict(method='ltr_v1',coverage='pooled',p99_ms=1,miss_rate_1000ms=0),dict(method='eaceg',coverage='pooled',p99_ms=2,miss_rate_1000ms=0)])
            csv_write(run/'missions.csv',[dict(method='ltr_v1',status='ok',energy_j=10),dict(method='eaceg',status='ok',energy_j=10)])
            with patch('hap_benchmark.reporting._verified_analysis',return_value=True):
                write_reports(run)
            import csv
            with (run/'report_method_summary.csv').open() as f: rows={x['method']:x for x in csv.DictReader(f)}
            self.assertEqual(float(rows['ltr_v1']['mean_gbit']),0)
            self.assertEqual(float(rows['eaceg']['v1_minus_method_gbit']),-2)
            self.assertEqual(rows['a2c']['mean_gbit'],'')
            self.assertIn('mean yield mà V1 thấp hơn: EACEG',(run/'technical_report_vi.md').read_text(encoding='utf-8'))


if __name__=='__main__':unittest.main()
