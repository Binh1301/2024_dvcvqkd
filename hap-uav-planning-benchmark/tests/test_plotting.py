"""Render temporary synthetic test fixtures; never publish them as observations."""
from __future__ import annotations

import csv
import gzip
import json
from pathlib import Path
import re
import tempfile
import unittest

from PIL import Image

from hap_benchmark.analysis import analyze, design_modules
from hap_benchmark.io import atomic_json, csv_write
from hap_benchmark.plots import plots, COLORS


class PlottingTests(unittest.TestCase):
    def test_missing_observations_produce_statuses_not_placeholder_figures(self):
        with tempfile.TemporaryDirectory() as folder:
            analyze(folder)
            result = plots(folder)
            self.assertEqual(len(result["figures"]), 10)
            self.assertTrue(all(x["status"] == "NOT_RUN" for x in result["figures"].values()))
            self.assertFalse(list((Path(folder) / "figures").glob("*.pdf")))

    def test_training_only_has_actual_curve_and_train_scope(self):
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder)
            target = run / "training" / "fixture-a2c"
            target.mkdir(parents=True)
            atomic_json(target / "progress.json", dict(method="a2c", status="PAUSED", steps=200))
            (target / "training_log.jsonl").write_text("\n".join(json.dumps(x) for x in [
                dict(event="episode", steps=100, key_gbit=0), dict(event="episode", steps=200, key_gbit=1)]) + "\n", encoding="utf-8")
            analyze(run)
            result = plots(run)
            self.assertEqual(result["figures"]["05_learning_curves"]["status"], "CURRENTLY_VERIFIED_PASS")
            self.assertTrue(result["figures"]["05_learning_curves"]["scope"].startswith("TRAIN"))
            self.assertEqual(result["figures"]["01_yield_coverage"]["status"], "NOT_RUN")

    def test_actual_csv_scope_vector_width_embedded_fonts_and_no_fake_deadline(self):
        _, timing = design_modules()
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder)
            row = dict(env_index="1", coverage_pct="40", method="ltr_v1", rep="1", protocol_id="UNIT_FIXTURE_ONLY",
                       weather_root="fixture-root", scenario_id="fixture-scenario", config_id="fixture-config", rep_id="fixture-rep",
                       status="ok", key_gbit=0, energy_j=1, duration_s=1, clear_s=0, violations=0)
            csv_write(run / "dev_missions.csv", [row])
            with gzip.open(run / "dev_decisions.csv.gz", "wt", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=timing.HEAD)
                writer.writeheader()
                writer.writerow({k: row[k] for k in timing.HEAD if k in row} | dict(slot=1, latency_ns=5_000_000_000, fallback=0, mode="fixed_work"))
            analyze(run)
            result = plots(run)
            item = result["figures"]["01_yield_coverage"]
            self.assertEqual(COLORS["ltr_v1"], "#009E73")
            self.assertEqual(item["scope"], "DEV_PARTIAL_DESCRIPTIVE")
            pdf = (run / "figures" / item["pdf"]).read_bytes()
            box = re.search(rb"/MediaBox\s*\[\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\]", pdf)
            self.assertIsNotNone(box)
            self.assertAlmostEqual((float(box.group(3)) - float(box.group(1))) / 72, 3.45)
            self.assertIn(b"/FontFile2", pdf)
            self.assertNotIn(b"/Subtype /Image", pdf)
            with Image.open(run / "figures" / item["png"]) as image:
                self.assertEqual(image.width, 2070)
            self.assertEqual(result["figures"]["04_deadline_yield"]["status"], "NOT_RUN")
            self.assertFalse((run / "figures" / "04_deadline_yield.pdf").exists())
            self.assertEqual(result["figures"]["03_yield_latency"]["status"], "NOT_RUN")


if __name__ == "__main__":
    unittest.main()
