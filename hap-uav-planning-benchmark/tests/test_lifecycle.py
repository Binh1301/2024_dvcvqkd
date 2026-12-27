"""Synthetic lifecycle fixtures; never generate or evaluate research weather."""
from __future__ import annotations

import csv
from array import array
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from hap_benchmark import lifecycle as life
from hap_benchmark.io import canonical, digest, sha


class LifecycleContracts(unittest.TestCase):
    def test_scenario_identity_is_stable_before_generation_and_root_specific(self):
        entry = dict(weather_root="a" * 32, weather_seed=543210)
        self.assertEqual(life.scenario_id(entry, 40), life.scenario_id(dict(entry), 40))
        self.assertNotEqual(life.scenario_id(entry, 20), life.scenario_id(entry, 40))
        self.assertNotEqual(life.scenario_id(entry, 40), life.scenario_id({**entry, "weather_seed": 543211}, 40))
        with self.assertRaises(life.LifecycleError):
            life.scenario_id(entry, 50)

    def test_common_config_excludes_seed_checkpoint_and_coverage(self):
        self.assertEqual(life._clean_config({"lr": .0001, "reward": "terminal"}),
                         digest({"lr": .0001, "reward": "terminal"}))
        for config in ({"seed": 1}, {"nested": {"checkpoint": "model.pt"}},
                       {"coverage_pct": 40}, {"model_path": "model.pt"}):
            with self.subTest(config=config), self.assertRaises(life.LifecycleError):
                life._clean_config(config)

    def test_selection_respects_latency_screen_and_declared_tie_break(self):
        def trial(identity, key, p99):
            return dict(config_id=identity, mean_gbit=key, pooled_p99_ms=p99)
        candidates = [trial("high-but-late", 100, 1000.001), trial("eligible", 2, 1000), trial("low", 1, 1)]
        self.assertEqual(life._choose(candidates)["config_id"], "eligible")
        self.assertEqual(life._choose([trial("b", 2, 10), trial("a", 2, 10)])["config_id"], "a")
        self.assertEqual(life._choose([trial("slow", 100, 2000), trial("fast", 0, 1001)])["config_id"], "fast")

    def test_incomplete_evidence_cannot_create_schedule_or_lock(self):
        with tempfile.TemporaryDirectory() as temporary:
            run = Path(temporary)
            with self.assertRaises(life.LifecycleError):
                life.freeze_protocol(run)
            self.assertFalse((run / "protocol.lock.json").exists())
            self.assertFalse((run / "plan.csv").exists())
            self.assertFalse((run / "weather").exists())

    def test_paths_cannot_escape_the_run(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = root / "run"
            run.mkdir()
            (root / "private.txt").write_text("synthetic unit fixture")
            for relative in ("../private.txt", str(root / "private.txt")):
                with self.subTest(relative=relative), self.assertRaises(life.LifecycleError):
                    life._path(run, relative)

    def test_paired_panel_needs_every_root_coverage_and_distinct_replicates(self):
        entries = [dict(index=i, weather_root=f"{i:032x}", weather_seed=90000+i) for i in (1, 2)]
        config_id = digest({"synthetic": True})
        def identifier(entry, coverage):
            return digest([entry["weather_root"], coverage])
        rows = [dict(env_index=entry["index"], coverage_pct=coverage, method="mcts", rep=rep,
                     weather_root=entry["weather_root"], scenario_id=identifier(entry, coverage),
                     config_id=config_id, rep_id=digest(["unit-replicate", rep]), key_gbit=float(entry["index"]+rep))
                for entry in entries for coverage in life.COVERAGES for rep in (1, 2, 3)]
        with tempfile.TemporaryDirectory() as temporary, patch.object(life, "scenario_id", side_effect=identifier), \
             patch.object(life, "_mission", return_value=array("q", [10, 1000])):
            result = life._panel(Path(temporary), rows, "mcts", config_id, [1, 2, 3], entries, {})
            self.assertEqual(result["mean_gbit"], 3.5)
            for damaged in (rows[:-1], rows+[rows[0]], [dict(row, rep_id="same") for row in rows],
                            [dict(rows[0], weather_root="bad")]+rows[1:]):
                with self.assertRaises(life.LifecycleError):
                    life._panel(Path(temporary), damaged, "mcts", config_id, [1, 2, 3], entries, {})

    def _lock_fixture(self, root):
        """Only the disk-lock mechanics use mocked scientific validation."""
        project = root / "project"
        (project / "src").mkdir(parents=True)
        (project / "design").mkdir()
        (project / "src" / "unit.py").write_text("# synthetic provenance fixture\n")
        (project / "design" / "unit.json").write_text("{}\n")
        (project / "pyproject.toml").write_text("# synthetic unit\n")
        (project / "requirements-lock.txt").write_text("# synthetic unit\n")
        run = root / "run"
        run.mkdir()
        manifest = {"roles": {"evaluation": [dict(index=i, weather_root=f"{i:032x}", weather_seed=1000+i)
                                              for i in range(1, 21)]}}
        (run / "seed_manifest.json").write_bytes(canonical(manifest))
        (run / "unit_evidence.json").write_text('{"fixture":true}\n')
        selected = {method: dict(config={}, replicates=[dict(rep=rep, rep_id=digest([method, rep]), model_path=None)
                    for rep in range(1, life.REPLICATES[method]+1)]) for method in life.METHODS}
        with patch.object(life, "ROOT", project):
            source = life._source_identity()
        core = dict(profile="extended", methods=list(life.METHODS), selected=selected,
                    seed_manifest_sha256=sha(run / "seed_manifest.json"), seed_manifest=manifest,
                    source_repository="unused-synthetic-release", public_snapshot_sha256="synthetic-public-digest",
                    source_identity=source, artifact_sha256={"unit_evidence.json": sha(run / "unit_evidence.json")},
                    scope="SYNTHETIC_UNIT_LOCK_ONLY; no research validation or evaluations")
        return project, run, core

    def test_lock_and_2160_cell_schedule_are_immutable_and_resumeable(self):
        with tempfile.TemporaryDirectory() as temporary:
            project, run, core = self._lock_fixture(Path(temporary))
            with patch.object(life, "ROOT", project), patch.object(life, "_validate_inputs", return_value=core), \
                 patch.object(life, "verify_release", return_value={"snapshot_sha256": "synthetic-public-digest"}), \
                 patch.object(life, "installed_identity", return_value={}):
                result = life.freeze_protocol(run)
                lock_bytes = (run / "protocol.lock.json").read_bytes()
                self.assertEqual(life.freeze_protocol(run), result)
                self.assertEqual((run / "protocol.lock.json").read_bytes(), lock_bytes)
                with (run / "plan.csv").open(newline="", encoding="utf-8") as stream:
                    rows = list(csv.DictReader(stream))
                self.assertEqual(len(rows), 2160)
                self.assertEqual(len({(r["env_index"], r["coverage_pct"], r["method"], r["rep"]) for r in rows}), 2160)
                self.assertTrue(all(r["key_gbit"] == "" and r["status"] == "" for r in rows))
                self.assertEqual(len({r["scenario_id"] for r in rows}), 80)
                self.assertTrue(all(r["env_index"] == "1" and r["coverage_pct"] == "20" for r in rows[:27]))
                (run / "unit_evidence.json").write_text('{"fixture":"tampered"}\n')
                with self.assertRaises(life.LifecycleError):
                    life.verify_lock(run)

    def test_source_or_plan_drift_rejects_evaluation_resume(self):
        with tempfile.TemporaryDirectory() as temporary:
            project, run, core = self._lock_fixture(Path(temporary))
            with patch.object(life, "ROOT", project), patch.object(life, "_validate_inputs", return_value=core), \
                 patch.object(life, "verify_release", return_value={"snapshot_sha256": "synthetic-public-digest"}), \
                 patch.object(life, "installed_identity", return_value={}):
                life.freeze_protocol(run)
                source = project / "src" / "unit.py"
                old = source.read_bytes()
                source.write_text("# changed producer\n")
                with self.assertRaises(life.LifecycleError):
                    life.verify_lock(run)
                source.write_bytes(old)
                (run / "plan.csv").write_text("incomplete fabricated schedule\n")
                with self.assertRaises(life.LifecycleError):
                    life.verify_lock(run)

    def test_true_tiny_training_export_matches_steps_pointer_model_and_producer(self):
        """Four genuine synthetic env steps, not a reduced scientific fit."""
        from hap_benchmark.training import run_training
        with tempfile.TemporaryDirectory() as temporary:
            run = Path(temporary)
            (run / "train_statistics.json").write_text('{"alpha":1.0}\n')
            provider_hash = "synthetic-unit-provider-only"
            def provider(episode, stream):
                return dict(scenario_id=f"unit-{episode}-{stream}", tape=np.zeros((9, 50, 50), np.uint8), max_steps=8)
            provider.manifest_hash = provider_hash
            folder = run / "tiny-training"
            result = run_training(dict(method="dqn", seed=91831, target_steps=4,
                    scenario_manifest_hash=provider_hash, scope="SYNTHETIC_UNIT_NOT_RESEARCH"), folder, provider)
            self.assertEqual(result["steps"], 4)
            with patch.object(life, "_provider_id", return_value=provider_hash):
                checked = life._training(run, "tiny-training/progress.json", "tiny-training/model.pt", "dqn", 4, {},
                                         {"lr": 3e-4, "reward": "terminal", "gamma": 1.0})
                self.assertEqual(checked["status"], "COMPLETE_BUDGET_LIMITED")
                with self.assertRaises(life.LifecycleError):
                    life._training(run, "tiny-training/progress.json", "tiny-training/model.pt", "dqn", 5, {})
                model = folder / "model.pt"
                with model.open("ab") as stream:
                    stream.write(b"tamper")
                with self.assertRaises(life.LifecycleError):
                    life._training(run, "tiny-training/progress.json", "tiny-training/model.pt", "dqn", 4, {})


if __name__ == "__main__":
    unittest.main()
