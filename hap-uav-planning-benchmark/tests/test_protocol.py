"""Small audit/seed integrity contracts; no training or full missions execute here."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from hap_benchmark.audit import (
    AuditFailure, ROLE_COUNTS, _first_difference, _write_new, create_seed_manifest,
    file_sha256, guard_scenario_generation, installed_identity, verify_release,
    validate_seed_registry,
)


def fake_release(root: Path):
    package = root / "src" / "hap_uav_cvqkd"
    resources = package / "_resources"
    resources.mkdir(parents=True)
    (package / "__init__.py").write_text('"""Unit fixture only."""\n', encoding="utf-8")
    (resources / "splits.json").write_text(json.dumps({"train_seeds": [123], "excluded_seeds": [456]}))
    (resources / "reserved_seed_hashes.json").write_text(json.dumps({
        "hashes": [hashlib.sha256(b"789").hexdigest()]}))
    files = {p.relative_to(root).as_posix(): file_sha256(p) for p in root.rglob("*") if p.is_file()}
    (root / "RELEASE_MANIFEST.json").write_text(json.dumps({"files": files}))
    return package


class AuditContracts(unittest.TestCase):
    def test_source_snapshot_detects_change_and_never_repairs(self):
        with tempfile.TemporaryDirectory() as temporary:
            release = Path(temporary) / "release"
            package = fake_release(release)
            result = verify_release(release)
            self.assertEqual(result["payload_entries"], 3)
            changed = package / "__init__.py"
            changed.write_text("# changed fixture\n")
            with self.assertRaises(AuditFailure):
                verify_release(release)
            self.assertEqual(changed.read_text(), "# changed fixture\n")

    def test_manifest_path_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            release = root / "release"
            fake_release(release)
            outside = root / "outside"
            outside.write_text("unit fixture")
            (release / "RELEASE_MANIFEST.json").write_text(json.dumps({
                "files": {"../outside": file_sha256(outside)}}))
            with self.assertRaises(AuditFailure):
                verify_release(release)

    def test_independent_wheel_must_have_every_source_resource(self):
        import shutil
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            release = root / "release"
            package = fake_release(release)
            installed = root / "installed"
            shutil.copytree(package, installed)
            self.assertEqual(installed_identity(release, installed_root=installed)["verified_files"], 3)
            (installed / "_resources" / "splits.json").unlink()
            with self.assertRaises(AuditFailure):
                installed_identity(release, installed_root=installed)
            with self.assertRaises(AuditFailure):
                installed_identity(release, installed_root=package)

    def test_new_receipts_refuse_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "receipt.json"
            _write_new(path, {"version": 1})
            digest = file_sha256(path)
            with self.assertRaises(FileExistsError):
                _write_new(path, {"version": 2})
            self.assertEqual(file_sha256(path), digest)

    def test_first_difference_is_strict_and_handles_native_nan(self):
        expected = np.array([[1.0, np.nan], [3.0, 4.0]])
        self.assertIsNone(_first_difference(expected.copy(), expected))
        actual = expected.copy()
        actual[1, 0] = np.nextafter(3.0, 4.0)
        first = _first_difference(actual, expected)
        self.assertEqual(first["index"], [1, 0])
        self.assertNotEqual(first["actual"], first["expected"])
        self.assertEqual(_first_difference([1], [[1]])["kind"], "shape")

    def test_fresh_manifest_disjoint_deterministic_and_sealed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            release = root / "release"
            fake_release(release)
            run = root / "run"
            manifest = create_seed_manifest(run, release, namespace="synthetic-unit-namespace")
            self.assertEqual({k: len(v) for k, v in manifest["roles"].items()}, ROLE_COUNTS)
            seeds = [r["weather_seed"] for rows in manifest["roles"].values() for r in rows]
            self.assertEqual(len(seeds), len(set(seeds)))
            self.assertFalse({123, 456, 789} & set(seeds))
            before = file_sha256(run / "seed_manifest.json")
            self.assertEqual(create_seed_manifest(run, release, namespace="synthetic-unit-namespace"), manifest)
            self.assertEqual(file_sha256(run / "seed_manifest.json"), before)
            with self.assertRaises(AuditFailure):
                create_seed_manifest(run, release, namespace="different-namespace")
            dev_root = manifest["roles"]["dev"][0]["weather_root"]
            self.assertEqual(guard_scenario_generation(run, "dev", dev_root)["index"], 1)
            evaluation = manifest["roles"]["evaluation"][0]["weather_root"]
            with self.assertRaises(AuditFailure):
                guard_scenario_generation(run, "evaluation", evaluation)
            _write_new(run / "protocol.lock.json", {"seed_manifest_sha256": before})
            self.assertEqual(guard_scenario_generation(run, "evaluation", evaluation)["index"], 1)
            with self.assertRaises(AuditFailure):
                guard_scenario_generation(run, "dev", evaluation)

    def test_seed_manifest_cannot_be_written_inside_readonly_release(self):
        with tempfile.TemporaryDirectory() as temporary:
            release = Path(temporary) / "release"
            fake_release(release)
            with self.assertRaises(ValueError):
                create_seed_manifest(release / "bad-output", release)
            self.assertFalse((release / "bad-output").exists())

    def test_seed_namespace_collision_is_excluded_without_protected_lookup(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            release = root / "release"
            package = fake_release(release)
            first = create_seed_manifest(root / "one", release, namespace="collision-unit-only")
            forbidden = first["roles"]["train"][0]["weather_seed"]
            registry = package / "_resources" / "reserved_seed_hashes.json"
            registry.write_text(json.dumps({"hashes": [hashlib.sha256(str(forbidden).encode()).hexdigest()]}))
            second = create_seed_manifest(root / "two", release, namespace="collision-unit-only")
            self.assertEqual(second["rejected_collisions"], 1)
            self.assertNotIn(forbidden, [r["weather_seed"] for rows in second["roles"].values() for r in rows])

    def test_added_public_registry_supplements_without_reseeding_or_rewriting(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            release = root / "release"
            package = fake_release(release)
            run = root / "run"
            original = create_seed_manifest(run, release, namespace="supplemental-validation-unit")
            before = (run / "seed_manifest.json").read_bytes()
            (package / "_resources" / "comparison.json").write_text(json.dumps({"development_seeds": [987654321]}))
            self.assertEqual(create_seed_manifest(run, release, namespace=original["namespace"]), original)
            receipt = validate_seed_registry(run, release)
            self.assertEqual(receipt["collisions"], 0)
            self.assertEqual(receipt["existing_roots_verified"], 94)
            self.assertEqual((run / "seed_manifest.json").read_bytes(), before)
            self.assertEqual(len(list(run.glob("seed_manifest_validation.*.json"))), 1)

    def test_added_registry_collision_fails_without_changing_original_allocation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            release = root / "release"
            package = fake_release(release)
            run = root / "run"
            original = create_seed_manifest(run, release, namespace="supplemental-collision-unit")
            before = (run / "seed_manifest.json").read_bytes()
            forbidden = original["roles"]["evaluation"][0]["weather_seed"]
            (package / "_resources" / "comparison.json").write_text(json.dumps({"development_seeds": [forbidden]}))
            with self.assertRaises(AuditFailure):
                create_seed_manifest(run, release, namespace=original["namespace"])
            self.assertEqual((run / "seed_manifest.json").read_bytes(), before)
            self.assertFalse(list(run.glob("seed_manifest_validation.*.json")))


if __name__ == "__main__":
    unittest.main()
