"""Read-only native-source audits, strict numerical replay and fresh seed registry.

Every audit creates a new attempt directory. The release checkout is never used
as an import path, test working directory, cache directory or build directory.
The evaluation guard concerns this independent planning study only; it does not
authorize access to the original project's Stage 4 or reserved held-out data.
"""
from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
import csv
import hashlib
import importlib.metadata
import importlib.util
import io
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
import time
import traceback
import uuid

DEFAULT_RELEASE = Path(__file__).resolve().parents[2] / "vendor" / "release"
FROZEN_SHA256 = "21e57d37a3a7fda34ae97872e28d5e619ab6f99ee7464c093e2f0342451f0467"
NATIVE_TEST_FILES = (
    "__init__.py", "test_cloud_information_modes.py", "test_eaceg.py",
    "test_eaceg_restoration.py", "test_ibrahim_cloud.py",
    "test_ieee2019_trajectory.py", "test_ltr_contract.py",
    "test_scientific_regression.py",
)
ROLE_COUNTS = {"train": 64, "smoke": 2, "dev": 8, "evaluation": 20}


class AuditFailure(RuntimeError):
    """The receipt remains available even when an audit fails closed."""


def file_sha256(path: str | Path) -> str:
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _read(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _json_bytes(value) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def _write_new_bytes(path: Path, payload: bytes) -> None:
    """Publish a complete file atomically and refuse replacement, including races."""
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=".pending-", dir=path.parent)
    temporary = Path(temporary)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        # Hard-link creation is atomic and fails if the destination exists.
        os.link(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _write_new(path: Path, value) -> None:
    _write_new_bytes(path, _json_bytes(value))


def _outside_release(run_dir: str | Path, release_root: str | Path) -> Path:
    run = Path(run_dir).resolve()
    release = Path(release_root).resolve()
    if run == release or run.is_relative_to(release):
        raise ValueError("Audit output must be outside the read-only release repository")
    return run


def verify_release(release_root: str | Path = DEFAULT_RELEASE, *, expected_entries=None) -> dict:
    """Verify the exact allowlisted public payload without reading private roots."""
    release = Path(release_root).resolve()
    manifest_path = release / "RELEASE_MANIFEST.json"
    manifest = _read(manifest_path)
    files = manifest.get("files")
    if not isinstance(files, dict) or not files:
        raise AuditFailure("Release manifest has no file map")
    if expected_entries is not None and len(files) != expected_entries:
        raise AuditFailure(f"Expected {expected_entries} release payload entries, found {len(files)}")
    actual = {}
    for relative, expected in sorted(files.items()):
        path = (release / relative).resolve()
        if not path.is_relative_to(release) or not path.is_file():
            raise AuditFailure(f"Unsafe or absent public payload: {relative}")
        digest = file_sha256(path)
        if digest != expected:
            raise AuditFailure(f"Public release payload mismatch: {relative}")
        actual[relative] = digest
    actual["RELEASE_MANIFEST.json"] = file_sha256(manifest_path)
    return {"release_root": str(release), "payload_entries": len(files), "files": actual,
            "snapshot_sha256": hashlib.sha256(_json_bytes(actual)).hexdigest()}


def _package_files(root: Path) -> dict:
    files = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if path.is_file() and "__pycache__" not in relative.parts and (
            path.suffix == ".py" or relative.parts[0] == "_resources"
        ):
            files[relative.as_posix()] = file_sha256(path)
    return files


def installed_identity(release_root=DEFAULT_RELEASE, *, installed_root=None) -> dict:
    """Check every installed scientific module/resource against the source bytes."""
    release = Path(release_root).resolve()
    if installed_root is None:
        spec = importlib.util.find_spec("hap_uav_cvqkd")
        if spec is None or spec.origin is None:
            raise AuditFailure("Native public wheel is not installed")
        installed = Path(spec.origin).resolve().parent
    else:
        installed = Path(installed_root).resolve()
    if installed.is_relative_to(release):
        raise AuditFailure("Native package must be installed independently, not imported from source")
    expected = _package_files(release / "src" / "hap_uav_cvqkd")
    actual = _package_files(installed)
    if not expected:
        raise AuditFailure("Native package source is absent")
    differing = sorted(k for k in expected.keys() | actual.keys() if expected.get(k) != actual.get(k))
    if differing:
        raise AuditFailure("Installed wheel/source mismatch: " + ", ".join(differing[:10]))
    return {"status": "CURRENTLY_VERIFIED_PASS", "installed_root": str(installed),
            "verified_files": len(actual), "files": actual}


def _hardware() -> dict:
    result = {"platform": platform.platform(), "machine": platform.machine(),
              "processor": platform.processor(), "logical_cpu_count": os.cpu_count(),
              "python_executable": sys.executable, "python_version": sys.version,
              "threads": {k: os.environ.get(k) for k in (
                  "OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS")}}
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes
        class MemoryStatus(ctypes.Structure):
            _fields_ = [("length", wintypes.DWORD), ("load", wintypes.DWORD)] + [
                (name, ctypes.c_ulonglong) for name in (
                    "total_physical", "available_physical", "total_page", "available_page",
                    "total_virtual", "available_virtual", "available_extended")]
        value = MemoryStatus()
        value.length = ctypes.sizeof(value)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(value)):
            result.update(total_ram_bytes=int(value.total_physical), available_ram_bytes=int(value.available_physical))
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
                result["cpu_model"] = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
        except OSError:
            pass
    else:
        try:
            result["total_ram_bytes"] = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
        except (ValueError, OSError, AttributeError):
            pass
    result["packages"] = dict(sorted((d.metadata["Name"], d.version) for d in importlib.metadata.distributions()
                                     if d.metadata.get("Name")))
    return result


def _first_difference(actual, expected) -> dict | None:
    """Bit-exact values/NaNs are the original Windows fixture contract."""
    import numpy as np
    actual, expected = np.asarray(actual), np.asarray(expected)
    if actual.shape != expected.shape:
        return {"kind": "shape", "actual": list(actual.shape), "expected": list(expected.shape)}
    equal = actual == expected
    if np.issubdtype(actual.dtype, np.inexact) and np.issubdtype(expected.dtype, np.inexact):
        equal = equal | (np.isnan(actual) & np.isnan(expected))
    if np.all(equal):
        return None
    index = tuple(int(i) for i in np.argwhere(~equal)[0])
    def scalar(x):
        value = x[index].item()
        return str(value) if isinstance(value, float) and not np.isfinite(value) else value
    return {"kind": "value", "index": list(index), "actual": scalar(actual), "expected": scalar(expected)}


def _save_npz(path: Path, **arrays):
    import numpy as np
    buffer = io.BytesIO()
    np.savez_compressed(buffer, **arrays)
    _write_new_bytes(path, buffer.getvalue())


def _rank_fixture(attempt: Path) -> dict:
    import numpy as np
    from hap_uav_cvqkd.resources import RESOURCE_ROOT, config
    from hap_uav_cvqkd.cloud.weather import representative
    from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot
    from hap_uav_cvqkd.learning.base_features import Observation
    from hap_uav_cvqkd.learning.ranker import load_frozen, frozen_selection
    from hap_uav_cvqkd.learning.features import FEATURES
    from hap_uav_cvqkd.planning.ltr_eaceg import select
    from hap_uav_cvqkd.qkd import terminal_key
    cfg = config()
    with np.load(RESOURCE_ROOT / "native_regression_fixture.npz", allow_pickle=False) as archive:
        fixture = {k: archive[k] for k in archive.files}
    snapshot = BinaryCloudSnapshot(representative(40)[0], np.zeros((50, 50)), 0.0, cfg)
    observation = Observation(fixture["q"], float(fixture["remaining"]), 0.0, int(fixture["slot"]), 0)
    spec = frozen_selection()["selected_hybrid"]
    model = load_frozen()
    record = select(observation, snapshot, model, **{k: spec[k] for k in (
        "kind", "policy", "horizon", "schema", "threshold")}, return_features=True)
    checks = {}
    mapping = {"candidate_q": "q", "predicted": "candidate_predicted_blockage",
               "ids": "score_indices", "scores": "rank_scores", "features": "feature_matrix"}
    for key, actual_key in mapping.items():
        checks[key] = _first_difference(record[actual_key], fixture[key])
    checks["selected"] = _first_difference(record["selected"], fixture["selected"])
    bits, estimate, exposure = terminal_key(fixture["key_q"], fixture["key_actual"])
    checks["prefix_exposure"] = _first_difference(exposure, fixture["key_exposure"])
    checks["prefix_key_bits"] = _first_difference(bits, fixture["key_bits"])
    _save_npz(attempt / "rank_fixture_actual.npz", **{k: record[v] for k, v in mapping.items()},
              selected=record["selected"], key_bits=bits, key_exposure=exposure)
    result = {"status": "CURRENTLY_VERIFIED_PASS" if all(v is None for v in checks.values()) else "FAILED",
              "comparisons": checks, "tolerance": "exact original Windows native fixture; NaNs compare equal",
              "feature_order": list(FEATURES), "frozen_selection": spec,
              "stored_rounds": model.get_booster().num_boosted_rounds(),
              "best_iteration": model.best_iteration, "active_prediction_rounds": model.best_iteration + 1,
              "physical_label": estimate["physical_label"],
              "composable_security_ready": estimate["composable_security_ready"]}
    _write_new(attempt / "rank_fixture.json", result)
    return result


def _native_tests(attempt: Path, release_root: Path) -> dict:
    directory = attempt / "native_tests"
    directory.mkdir()
    copied = {}
    for filename in NATIVE_TEST_FILES:
        source = release_root / "tests" / filename
        if not source.is_file():
            raise AuditFailure(f"Missing allowlisted native test: {filename}")
        _write_new_bytes(directory / filename, source.read_bytes())
        copied[filename] = file_sha256(source)
    temporary = attempt / "temporary"
    temporary.mkdir()
    env = os.environ.copy()
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1", TEMP=str(temporary), TMP=str(temporary),
               MPLCONFIGDIR=str(temporary / "matplotlib"), XDG_CACHE_HOME=str(temporary / "cache"))
    # Never carry a source-checkout import path into the independent interpreter.
    env.pop("PYTHONPATH", None)
    code = (
        "import json,sys,unittest; from pathlib import Path; "
        "suite=unittest.defaultTestLoader.discover(sys.argv[1],pattern='test_*.py'); "
        "result=unittest.TextTestRunner(verbosity=2).run(suite); "
        "payload=dict(tests_run=result.testsRun,failures=len(result.failures),errors=len(result.errors),"
        "skipped=len(result.skipped),successful=result.wasSuccessful()); "
        "Path(sys.argv[2]).write_text(json.dumps(payload),encoding='utf-8'); "
        "sys.exit(0 if result.wasSuccessful() else 1)"
    )
    started = time.perf_counter()
    result_file = attempt / "native_test_result.json"
    process = subprocess.run([sys.executable, "-B", "-X", "utf8", "-c", code, str(directory), str(result_file)],
                             cwd=attempt, env=env, capture_output=True, encoding="utf-8", timeout=1800)
    _write_new_bytes(attempt / "native_tests_stdout.log", process.stdout.encode("utf-8"))
    _write_new_bytes(attempt / "native_tests_stderr.log", process.stderr.encode("utf-8"))
    result = _read(result_file) if result_file.exists() else {"successful": False, "tests_run": 0}
    result.update(returncode=process.returncode, elapsed_s=time.perf_counter() - started, copied_files=copied)
    result["status"] = "CURRENTLY_VERIFIED_PASS" if (
        process.returncode == 0 and result["successful"] and result["tests_run"] == 92 and result.get("skipped", 0) == 0
    ) else "FAILED"
    return result


def _source_trace(release_root: Path) -> list:
    targets = {
        "planning/baselines.py": ["candidates"],
        "planning/eaceg.py": ["select_eaceg", "run_eaceg"],
        "planning/ltr_eaceg.py": ["select", "highest", "preference", "margin_choice"],
        "learning/features.py": ["context", "admissible", "feature_matrix", "forecast"],
        "learning/ranker.py": ["load_frozen", "frozen_selection"],
        "cloud/information.py": ["predict_one_step"],
        "simulation/mission.py": ["run", "run_ltr", "validate"],
        "qkd/__init__.py": ["terminal_key"],
        "qkd/mission.py": ["exposure", "key_estimates"],
    }
    rows = []
    for relative, functions in targets.items():
        path = release_root / "src" / "hap_uav_cvqkd" / relative
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        for function in functions:
            matches = [i for i, line in enumerate(lines, 1) if re.match(r"\s*def " + function + r"\(", line)]
            rows.append({"path": "src/hap_uav_cvqkd/" + relative, "function": function,
                         "lines": matches, "sha256": file_sha256(path)})
    return rows


def _attempt(run_dir: str | Path, name: str, release_root) -> Path:
    run = _outside_release(run_dir, release_root)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    attempt = run / "audit" / name / (stamp + "-" + uuid.uuid4().hex[:8])
    attempt.mkdir(parents=True, exist_ok=False)
    return attempt


def lightweight_audit(run_dir, release_root=DEFAULT_RELEASE) -> dict:
    """Check source, installed wheel, 92 native tests and exact ranking/key fixtures."""
    release = Path(release_root).resolve()
    attempt = _attempt(run_dir, "lightweight", release)
    result = {"scope": "Independent legacy frozen-V1 planning benchmark audit", "attempt": str(attempt),
              "status": "FAILED", "original_repository_accessed": False, "reserved_outcomes_accessed": False}
    started = time.perf_counter()
    before = None
    try:
        before = verify_release(release, expected_entries=190)
        _write_new(attempt / "source_before.json", before)
        result["installed_identity"] = installed_identity(release)
        result["runtime"] = _hardware()
        from hap_uav_cvqkd.resources import RESOURCE_ROOT, config, verify_resources, read
        result["resource_files"] = len(verify_resources()["files"])
        result["physical_config"] = asdict(config())
        result["scientific_configuration"] = read(RESOURCE_ROOT / "configuration.json")
        result["cloud_config"] = read(RESOURCE_ROOT / "cloud.json")
        result["source_trace"] = _source_trace(release)
        frozen = read(RESOURCE_ROOT / "models" / "final_frozen.json")
        digest = file_sha256(RESOURCE_ROOT / "models" / frozen["selected_hybrid"]["model"] / "model.ubj")
        if digest != FROZEN_SHA256 or frozen["model_sha256"] != FROZEN_SHA256:
            raise AuditFailure("Frozen LTR-EACEG V1 identity differs from approved checkpoint")
        result["frozen_model_sha256"] = digest
        result["frozen_settings"] = frozen["selected_hybrid"]
        result["rank_fixture"] = _rank_fixture(attempt)
        result["native_tests"] = _native_tests(attempt, release)
        after = verify_release(release, expected_entries=190)
        _write_new(attempt / "source_after.json", after)
        result["source_unchanged"] = before["files"] == after["files"]
        result["status"] = "CURRENTLY_VERIFIED_PASS" if all((result["source_unchanged"],
            result["rank_fixture"]["status"] == "CURRENTLY_VERIFIED_PASS",
            result["native_tests"]["status"] == "CURRENTLY_VERIFIED_PASS")) else "FAILED"
    except Exception as error:
        result.update(error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
    finally:
        if before is not None and "source_unchanged" not in result:
            try:
                result["source_unchanged"] = before["files"] == verify_release(release)["files"]
            except Exception as error:
                result["source_unchanged"] = False
                result["source_after_error"] = str(error)
        result["elapsed_s"] = time.perf_counter() - started
        _write_new(attempt / "receipt.json", result)
    if result["status"] != "CURRENTLY_VERIFIED_PASS":
        raise AuditFailure(f"Lightweight audit failed; see {attempt / 'receipt.json'}")
    return result


def full_regression(run_dir, release_root=DEFAULT_RELEASE) -> dict:
    """Replay exposed seed529959808/p40 full EACEG and V1, with exact native tolerances."""
    release = Path(release_root).resolve()
    attempt = _attempt(run_dir, "full_regression", release)
    result = {"status": "FAILED", "attempt": str(attempt), "seed": 529959808, "coverage_pct": 40,
              "scope": "Exposed packaged development fixture only; never Stage 4 or new evaluation", "missions": {}}
    started = time.perf_counter()
    before = None
    try:
        before = verify_release(release, expected_entries=190)
        installed_identity(release)
        _write_new(attempt / "source_before.json", before)
        import numpy as np
        from hap_uav_cvqkd.resources import RESOURCE_ROOT, read
        from hap_uav_cvqkd.cloud.weather import representative
        from hap_uav_cvqkd.simulation.mission import run
        from hap_uav_cvqkd.qkd import terminal_key
        masks = representative(40)
        expected_metrics = read(RESOURCE_ROOT / "representative_metrics.json")
        for method in ("EACEG", "LTR-EACEG"):
            mission_started = time.perf_counter()
            arrays, meta = run(method, masks)
            with np.load(RESOURCE_ROOT / "missions" / f"{method}_p40.npz", allow_pickle=False) as archive:
                expected = {k: archive[k] for k in archive.files}
            expected["clear_total"] = np.r_[0.0, np.cumsum(expected["actual"][1:] == 0)]
            expected["blocked_total"] = np.r_[0.0, np.cumsum(expected["actual"][1:] == 1)]
            required = ("q", "energy", "remaining", "actual", "selected", "clear_total", "blocked_total")
            checks = {key: _first_difference(arrays[key], expected[key]) for key in required}
            for key in ("baseline_selected", "override", "rank_margin", "predicted_selected", "predicted_clear"):
                if key in expected and key in arrays:
                    checks[key] = _first_difference(arrays[key], expected[key])
            bits, estimate, exposure = terminal_key(arrays["q"], arrays["actual"])
            row = next(x for x in expected_metrics if x["algorithm"] == method and x["coverage_percent"] == 40)
            checks["terminal_key_bits"] = _first_difference(bits, row["PE_key_bits"])
            checks["mission_slots"] = _first_difference(len(arrays["q"]) - 1, row["mission_duration_s"])
            checks["clear_slots"] = _first_difference(int((arrays["actual"][1:] == 0).sum()), row["unblocked_duration_s"])
            _save_npz(attempt / f"{method}_actual.npz", **arrays, key_bits=bits, key_exposure=exposure)
            result["missions"][method] = {
                "status": "CURRENTLY_VERIFIED_PASS" if all(v is None for v in checks.values()) else "FAILED",
                "comparisons": checks, "first_difference": next(((key, value) for key, value in checks.items() if value), None),
                "key_bits": bits, "mission_slots": len(arrays["q"]) - 1,
                "propulsion_energy_j": float(arrays["energy"].sum()),
                "clear_s": float(arrays["clear_total"][-1]), "termination_reason": meta["termination_reason"],
                "elapsed_s": time.perf_counter() - mission_started,
                "tolerance": "Original Windows exact array/key fixture; no widening",
                "physical_label": estimate["physical_label"], "composable_security_ready": False,
            }
            _write_new(attempt / f"{method}_receipt.json", result["missions"][method])
        after = verify_release(release, expected_entries=190)
        _write_new(attempt / "source_after.json", after)
        result["source_unchanged"] = before["files"] == after["files"]
        result["status"] = "CURRENTLY_VERIFIED_PASS" if result["source_unchanged"] and all(
            x["status"] == "CURRENTLY_VERIFIED_PASS" for x in result["missions"].values()) else "FAILED"
    except Exception as error:
        result.update(error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
    finally:
        if before is not None and "source_unchanged" not in result:
            try:
                result["source_unchanged"] = before["files"] == verify_release(release)["files"]
            except Exception as error:
                result["source_unchanged"] = False
                result["source_after_error"] = str(error)
        result["elapsed_s"] = time.perf_counter() - started
        _write_new(attempt / "receipt.json", result)
    if result["status"] != "CURRENTLY_VERIFIED_PASS":
        raise AuditFailure(f"Full numerical regression failed; see {attempt / 'receipt.json'}")
    return result


def _known_seed_hashes(release_root: Path) -> tuple[set, dict]:
    resources = release_root / "src" / "hap_uav_cvqkd" / "_resources"
    sources = {}
    hashes = set()
    def add(seed):
        hashes.add(hashlib.sha256(str(int(seed)).encode("ascii")).hexdigest())
    def walk(value, seed_context=False):
        if isinstance(value, dict):
            for key, child in value.items():
                walk(child, seed_context or "seed" in key.lower())
        elif isinstance(value, list):
            for child in value:
                walk(child, seed_context)
        elif seed_context and isinstance(value, int) and not isinstance(value, bool):
            add(value)
    for relative in ("splits.json", "comparison.json", "models/final_frozen.json",
                     "representative_weather.json", "cloud.json"):
        path = resources / relative
        if path.is_file():
            walk(_read(path))
            sources[relative] = file_sha256(path)
    for relative in ("tables/per_mission_results.csv", "tables/aggregate_statistics.csv",
                     "tables/comparison_summary.csv", "dataset/train.csv", "dataset/calibration.csv"):
        path = resources / relative
        if path.is_file():
            with path.open(encoding="utf-8-sig", newline="") as stream:
                for row in csv.DictReader(stream):
                    for key, value in row.items():
                        if key and key.lower() in ("seed", "weather_seed", "environment_seed") and value:
                            add(value)
            sources[relative] = file_sha256(path)
    path = resources / "reserved_seed_hashes.json"
    if not path.is_file():
        raise AuditFailure("Authorized reserved-seed hash guard is missing")
    reserved = _read(path).get("hashes", [])
    if any(not re.fullmatch(r"[0-9a-f]{64}", value) for value in reserved):
        raise AuditFailure("Invalid reserved-seed hash registry")
    hashes.update(reserved)
    sources["reserved_seed_hashes.json"] = file_sha256(path)
    return hashes, {"files": sources, "denied_seed_hash_count": len(hashes), "reserved_hash_count": len(reserved)}


def create_seed_manifest(run_dir, release_root=DEFAULT_RELEASE, *, namespace=None) -> dict:
    """Allocate new disjoint weather roots; this function never generates weather."""
    import numpy as np
    release = Path(release_root).resolve()
    run = _outside_release(run_dir, release)
    namespace = namespace or ("hap-uav-planning-benchmark:extended:v1:" + run.name)
    if not isinstance(namespace, str) or not namespace.strip():
        raise ValueError("A nonempty independent seed namespace is required")
    denied, evidence = _known_seed_hashes(release)
    path = run / "seed_manifest.json"
    existing = None
    if path.exists():
        existing = _read(path)
        if existing.get("namespace") != namespace:
            raise AuditFailure("Existing seed manifest does not match its namespace")
        validate_seed_registry(run, release)
        _validate_seed_manifest(existing, denied)
    used = set(denied)
    roles = {}
    rejected = 0
    for role, count in ROLE_COUNTS.items():
        entries = []
        counter = 0
        while len(entries) < count:
            digest = hashlib.sha256(f"{namespace}:weather:{role}:{counter}".encode("utf-8")).digest()
            counter += 1
            words = np.frombuffer(digest, dtype="<u4").tolist()
            seed = int(np.random.SeedSequence(words).generate_state(1, dtype=np.uint32)[0])
            hashed = hashlib.sha256(str(seed).encode("ascii")).hexdigest()
            if hashed in used:
                rejected += 1
                continue
            used.add(hashed)
            root = digest[:16].hex()
            rng = {}
            for domain in ("policy", "training", "search", "profiling"):
                domain_digest = hashlib.sha256(f"{namespace}:{domain}:{root}".encode("utf-8")).digest()
                rng[domain] = int(np.random.SeedSequence(np.frombuffer(domain_digest, dtype="<u4").tolist())
                                  .generate_state(1, dtype=np.uint32)[0])
            entries.append({"index": len(entries) + 1, "weather_root": root, "weather_seed": seed, "rng": rng})
        roles[role] = entries
    result = {
        "version": "fresh-weather-roots-v1", "namespace": namespace, "roles": roles,
        "role_counts": ROLE_COUNTS, "exclusion_evidence": evidence, "rejected_collisions": rejected,
        "generation": "SHA256 domain namespace -> NumPy SeedSequence -> native uint32 seed; 128-bit opaque root ID",
        "evaluation_generation_requires_protocol_lock": True,
        "independence_scope": "Disjoint against authorized public splits, tables, datasets and reserved-seed hashes only",
        "historical_limitations": "Broader unlisted historical roots are unknown; no claim of proved disjointness from them",
        "protected_data_accessed": False, "weather_generated": False,
    }
    _validate_seed_manifest(result, denied)
    if existing is not None:
        # Newly discovered *additional public metadata* may enlarge the guard.
        # Existing allocated roots and bytes must never be replaced in response.
        if ({k: v for k, v in existing.items() if k != "exclusion_evidence"} !=
            {k: v for k, v in result.items() if k != "exclusion_evidence"}):
            raise AuditFailure("Existing seed manifest differs from the deterministic allocated mapping")
        return existing
    _write_new(path, result)
    return result


def validate_seed_registry(run_dir, release_root=DEFAULT_RELEASE) -> dict | None:
    """Supplement an older allocation guard without changing a single seed byte.

    Only added authorized public registry files are accepted. Every previously
    recorded file must retain its checksum, and all existing roots must pass the
    complete current denylist. A collision fails closed instead of reseeding.
    """
    run = _outside_release(run_dir, release_root)
    path = run / "seed_manifest.json"
    manifest = _read(path)
    denied, evidence = _known_seed_hashes(Path(release_root).resolve())
    _validate_seed_manifest(manifest, denied)
    previous = manifest.get("exclusion_evidence", {})
    old_files = previous.get("files", {})
    if not old_files or any(evidence["files"].get(key) != value for key, value in old_files.items()):
        raise AuditFailure("Previously recorded seed-exclusion inputs changed or disappeared")
    if previous == evidence:
        return None
    registry_hash = hashlib.sha256(_json_bytes(evidence)).hexdigest()
    receipt = dict(status="CURRENTLY_VERIFIED_PASS", seed_manifest_sha256=file_sha256(path),
                   previous_exclusion_evidence=previous, current_exclusion_evidence=evidence,
                   registry_sha256=registry_hash, existing_roots_verified=sum(ROLE_COUNTS.values()),
                   collisions=0, allocation_bytes_unchanged=True, previously_recorded_files_unchanged=True,
                   protected_data_accessed=False,
                   scope="Supplemental collision validation against additional authorized public registry files; no reseeding")
    receipt_path = run / ("seed_manifest_validation." + registry_hash + ".json")
    if receipt_path.exists():
        if _read(receipt_path) != receipt:
            raise AuditFailure("Supplemental seed collision-validation receipt changed")
    else:
        _write_new(receipt_path, receipt)
    return receipt


def _validate_seed_manifest(manifest: dict, denied: set) -> None:
    roles = manifest.get("roles", {})
    if set(roles) != set(ROLE_COUNTS):
        raise AuditFailure("Seed manifest has unexpected split roles")
    seeds, roots = set(), set()
    for role, count in ROLE_COUNTS.items():
        if len(roles[role]) != count:
            raise AuditFailure(f"Expected {count} roots for {role}")
        for index, row in enumerate(roles[role], 1):
            seed, root = row["weather_seed"], row["weather_root"]
            if type(seed) is not int or not 0 <= seed <= 2**32 - 1 or row["index"] != index:
                raise AuditFailure("Invalid native weather seed or split index")
            if not re.fullmatch(r"[0-9a-f]{32}", root) or seed in seeds or root in roots:
                raise AuditFailure("Duplicate/invalid weather root or seed")
            if hashlib.sha256(str(seed).encode("ascii")).hexdigest() in denied:
                raise AuditFailure("Historical or reserved weather seed collision")
            if set(row["rng"]) != {"policy", "training", "search", "profiling"}:
                raise AuditFailure("Separate RNG domains are required")
            seeds.add(seed)
            roots.add(root)


def guard_scenario_generation(run_dir, role: str, weather_root: str) -> dict:
    """Resolve only allocated roots; evaluation needs the immutable manifest lock."""
    run = Path(run_dir).resolve()
    path = run / "seed_manifest.json"
    manifest = _read(path)
    if role not in ROLE_COUNTS:
        raise AuditFailure("Only fresh train/smoke/dev/evaluation roles are allowed")
    matches = [r for r in manifest["roles"][role] if r["weather_root"] == weather_root]
    if len(matches) != 1:
        raise AuditFailure("Weather root is not allocated to the requested role")
    if role == "evaluation":
        lock_path = run / "protocol.lock.json"
        if not lock_path.is_file():
            raise AuditFailure("Evaluation weather is sealed until protocol/model/dev freeze")
        lock = _read(lock_path)
        if lock.get("seed_manifest_sha256") != file_sha256(path):
            raise AuditFailure("Evaluation lock does not bind the exact fresh seed manifest")
    return matches[0]


audit = lightweight_audit
