"""Fail-closed freeze for this independent, fresh-weather extended benchmark.

Freezing requires the actual development panels, final checkpoints and native
regressions. It grants no access to the original project's Stage 4 or held-out
data. The protocol ID hashes the immutable core; the final lock additionally
binds the generated schedule without creating a circular hash dependency.
"""
from __future__ import annotations

from array import array
from dataclasses import asdict
import csv
import gzip
import hashlib
import inspect
import io
import json
import math
from pathlib import Path
import re

import numpy as np

from .audit import (AuditFailure, DEFAULT_RELEASE, FROZEN_SHA256, _validate_seed_manifest, validate_seed_registry,
                    _known_seed_hashes, _write_new_bytes, verify_release, installed_identity)
from .io import ROOT, canonical, derive_seed, digest, read, sha

METHODS = ("ltr_v1", "eaceg", "a2c", "dqn", "ppo", "d3qn", "beam", "mcts", "ranknet", "cem", "sac")
RL = ("a2c", "dqn", "ppo", "d3qn", "sac")
SEARCH = ("beam", "mcts", "cem")
COVERAGES = (20, 40, 60, 80)
REPLICATES = {m: (1 if m in ("ltr_v1", "eaceg", "beam") else 3) for m in METHODS}
PILOT_STEPS = 100000
FINAL_STEPS = 1000000
DEV_ROOTS = 8
EVALUATION_ROOTS = 20
PASS = "CURRENTLY_VERIFIED_PASS"
RESULT_FIELDS = ("status", "key_gbit", "energy_j", "duration_s", "clear_s", "violations")
PLAN_FIELDS = ("env_index", "coverage_pct", "method", "rep", "protocol_id", "weather_root",
               "scenario_id", "config_id", "rep_id", *RESULT_FIELDS)


class LifecycleError(AuditFailure):
    """An incomplete or changed study cannot open the evaluation gate."""


def scenario_id(entry, coverage):
    """Bind a scenario before weather generation, with no future outcomes."""
    from hap_uav_cvqkd.resources import config
    from hap_uav_cvqkd.cloud import generator
    from . import scenario
    if coverage not in COVERAGES:
        raise LifecycleError("Only the four prespecified coverage levels are allowed")
    return digest(dict(weather_root=entry["weather_root"], weather_seed=entry["weather_seed"],
        coverage_pct=coverage, native_config=asdict(config()),
        scenario_builder_sha256=sha(Path(scenario.__file__)), cloud_generator_sha256=sha(Path(generator.__file__))))


def _source_identity():
    root = Path(ROOT)
    paths = sorted((root / "src").rglob("*.py")) + sorted((root / "design").glob("*"))
    paths += [root / "requirements-lock.txt", root / "pyproject.toml", root / "continue_extended.py", root / "pc_device.py", root / "pc_resume.py"]
    if not (root / "requirements-lock.txt").is_file():
        raise LifecycleError("An exact dependency lock is required")
    return {p.relative_to(root).as_posix(): sha(p) for p in paths if p.is_file()}


def _path(run: Path, relative) -> Path:
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        raise LifecycleError("Run artifacts require nonempty relative paths")
    path = (run / relative).resolve()
    if not path.is_relative_to(run) or not path.is_file():
        raise LifecycleError("Missing or unsafe run artifact: " + relative)
    return path


def _bind(run: Path, relative, bindings: dict, expected=None) -> Path:
    path = _path(run, relative)
    key = path.relative_to(run).as_posix()
    actual = sha(path) if key not in bindings else bindings[key]
    if expected is not None and actual != expected:
        raise LifecycleError("Artifact checksum mismatch: " + relative)
    bindings[key] = actual
    return path


def _clean_config(config):
    if not isinstance(config, dict):
        raise LifecycleError("Method configuration must be a dictionary")
    def walk(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if any(token in key.lower() for token in ("seed", "checkpoint", "coverage", "rep_id", "model_path")):
                    raise LifecycleError("Method config must exclude seeds, checkpoints and coverage: " + key)
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)
    walk(config)
    canonical(config)
    return digest(config)


def _choose(trials):
    eligible = [t for t in trials if t["pooled_p99_ms"] <= 1000]
    if eligible:
        return min(eligible, key=lambda t: (-t["mean_gbit"], t["pooled_p99_ms"], t["config_id"]))
    return min(trials, key=lambda t: (t["pooled_p99_ms"], -t["mean_gbit"], t["config_id"]))


def _number(value, label):
    try:
        value = float(value)
    except (ValueError, TypeError) as error:
        raise LifecycleError("Invalid " + label) from error
    if not math.isfinite(value) or value < 0:
        raise LifecycleError("Invalid " + label)
    return value


def _mission(run, row, bindings):
    """Verify saved mission identity/artifacts and return raw action latencies."""
    trajectory = _bind(run, row.get("trajectory_path"), bindings)
    folder = trajectory.parent
    receipt_path = _bind(run, (folder / "receipt.json").relative_to(run).as_posix(), bindings)
    receipt = read(receipt_path)
    if receipt.get("status") != "ok" or receipt.get("row") != row:
        raise LifecycleError("Development row differs from its completed mission receipt")
    from .runner import online_producer_identity
    producer = online_producer_identity()
    producer_id = digest(producer)
    registry = _bind(run, "producer_registry/" + producer_id + ".json", bindings)
    if receipt.get("producer_id") != producer_id or read(registry) != producer:
        raise LifecycleError("Mission was produced by different online scientific code/resources")
    identity_path = _bind(run, (folder / "identity.json").relative_to(run).as_posix(), bindings)
    if read(identity_path) != receipt.get("identity"):
        raise LifecycleError("Development mission identity changed")
    if any(row.get(k) != v for k, v in receipt["identity"].items()):
        raise LifecycleError("Development identity is inconsistent with its row")
    for relative, expected in receipt.get("artifacts", {}).items():
        file = (folder / relative).resolve()
        if not file.is_relative_to(folder):
            raise LifecycleError("Mission artifact escapes its directory")
        _bind(run, file.relative_to(run).as_posix(), bindings, expected)
    if not {"trajectory.npz", "decisions.csv.gz", "identity.json"}.issubset(receipt.get("artifacts", {})):
        raise LifecycleError("Mission receipt lacks required raw artifacts")
    if row.get("status") != "ok" or _number(row.get("violations"), "violations") != 0:
        raise LifecycleError("Unsuccessful or physically invalid development mission")
    for key in ("key_gbit", "energy_j", "duration_s", "clear_s"):
        _number(row.get(key), key)
    if float(row["clear_s"]) > float(row["duration_s"]) or (float(row["clear_s"]) == 0 and float(row["key_gbit"]) != 0):
        raise LifecycleError("Inconsistent clear time or key yield")
    duration = float(row["duration_s"])
    if duration != int(duration) or duration > 3000:
        raise LifecycleError("Invalid native mission slot count")
    latencies = array("q")
    with gzip.open(folder / "decisions.csv.gz", "rt", encoding="utf-8-sig", newline="") as stream:
        for index, decision in enumerate(csv.DictReader(stream), 1):
            if int(decision["slot"]) != index or decision.get("mode") != "fixed_work":
                raise LifecycleError("Missing/duplicate action timing or wrong timing mode")
            for key in ("env_index", "coverage_pct", "method", "rep", "protocol_id", "scenario_id", "rep_id"):
                if str(decision.get(key)) != str(row.get(key)):
                    raise LifecycleError("Timing identity differs from mission: " + key)
            nanoseconds = int(decision["latency_ns"])
            if nanoseconds < 0 or decision.get("fallback") not in ("0", "1"):
                raise LifecycleError("Invalid raw timing entry")
            latencies.append(nanoseconds)
    if len(latencies) != int(duration):
        raise LifecycleError("Timing count differs from actual executed mission duration")
    with np.load(trajectory, allow_pickle=False) as arrays:
        if "latency_ns" not in arrays or not np.array_equal(arrays["latency_ns"], latencies):
            raise LifecycleError("Trajectory and compressed raw timings differ")
        from hap_uav_cvqkd.resources import config
        from hap_uav_cvqkd.simulation.mission import validate
        native = config()
        validate(arrays, native)
        if len(arrays["q"]) != int(duration) + 1 or float(arrays["energy"].sum()) != float(row["energy_j"]):
            raise LifecycleError("Mission duration/energy differ from the actual trajectory")
        if int(np.sum(arrays["actual"][1:] == 0)) * native.dt_s != float(row["clear_s"]):
            raise LifecycleError("Mission clear time differs from its actual arrival states")
        if row.get("termination_reason") == "HORIZON_REACHED" and duration != 3000:
            raise LifecycleError("A short diagnostic horizon cannot enter scientific development selection")
        if row.get("termination_reason") not in ("HORIZON_REACHED", "NO_FEASIBLE_ACTION"):
            raise LifecycleError("A development mission must reach a true native terminal")
    return latencies


def _weather(run, entry, bindings):
    """Bind the actual offline weather tapes to their allocated fresh root."""
    from . import scenario
    folder = run / "weather" / entry["weather_root"]
    metadata = read(_bind(run, (folder / "scenario.json").relative_to(run).as_posix(), bindings))
    if (metadata.get("root_seed") != entry["weather_seed"] or
        metadata.get("cloud_config") != asdict(scenario.native_cloud_config(entry["weather_seed"])) or
        metadata.get("builder_sha256") != sha(Path(scenario.__file__))):
        raise LifecycleError("Weather tape producer or root does not match the sealed fresh scenario")
    expected_files = {f"p{coverage}.npy" for coverage in COVERAGES}
    if set(metadata.get("files", {})) != expected_files:
        raise LifecycleError("Every fresh root needs all four same-noise coverage tapes")
    for relative, expected in metadata["files"].items():
        path = (folder / relative).resolve()
        if not path.is_relative_to(folder):
            raise LifecycleError("Weather artifact escapes its allocated root")
        _bind(run, path.relative_to(run).as_posix(), bindings, expected)
    payload = {key: value for key, value in metadata.items() if key != "scenario_id"}
    if metadata.get("scenario_id") != hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest():
        raise LifecycleError("Offline weather metadata identity changed")


def _panel(run, rows, method, config_id, replicas, entries, bindings):
    expected = {(e["index"], coverage, rep) for e in entries for coverage in COVERAGES for rep in replicas}
    observed = set()
    raw = array("q")
    rep_ids = {}
    for row in rows:
        try:
            cell = (int(row["env_index"]), int(row["coverage_pct"]), int(row["rep"]))
        except (ValueError, KeyError, TypeError) as error:
            raise LifecycleError("Invalid development cell") from error
        if cell not in expected or cell in observed or row.get("method") != method or row.get("config_id") != config_id:
            raise LifecycleError("Duplicate, unexpected or mismatched development cell")
        observed.add(cell)
        entry = next(e for e in entries if e["index"] == cell[0])
        if row.get("weather_root") != entry["weather_root"] or row.get("scenario_id") != scenario_id(entry, cell[1]):
            raise LifecycleError("Development environment does not match its frozen fresh root")
        if rep_ids.setdefault(cell[2], row["rep_id"]) != row["rep_id"]:
            raise LifecycleError("Checkpoint/search replicate identity changed across development")
        raw.extend(_mission(run, row, bindings))
    if observed != expected:
        raise LifecycleError(f"Incomplete development panel for {method}: {len(observed)}/{len(expected)}")
    if len(set(rep_ids.values())) != len(replicas) or not raw:
        raise LifecycleError("Collapsed replicates or missing actual action timings")
    return dict(mean_gbit=float(np.mean([float(r["key_gbit"]) for r in rows])),
                pooled_p99_ms=float(np.quantile(np.asarray(raw), .99)) / 1e6)


def _provider_id(run):
    from .pipeline import ScenarioPool
    from . import scenario
    return digest(dict(seed_manifest_sha256=sha(run / "seed_manifest.json"), role="train",
                       scenario_builder_sha256=sha(Path(scenario.__file__)),
                       coverages=list(COVERAGES),
                       provider_recipe=inspect.getsource(ScenarioPool)))


def _training(run, relative, model_relative, method, steps, bindings, selected_config=None):
    progress_path = _bind(run, relative, bindings)
    progress = read(progress_path)
    if progress.get("status") != "COMPLETE_BUDGET_LIMITED" or progress.get("method") != method:
        raise LifecycleError("RL training is incomplete or has the wrong method")
    if progress.get("steps") != steps or progress.get("target_steps") != steps:
        raise LifecycleError("RL actual interaction budget does not match the extended protocol")
    if progress.get("independent_training_scenarios") != _provider_id(run):
        raise LifecycleError("RL training does not bind the fresh train cohort/provider")
    pointer = progress.get("checkpoint", {})
    if pointer.get("steps") != steps or not re.fullmatch(r"[0-9a-f]{64}", str(pointer.get("sha256", ""))):
        raise LifecycleError("Training pointer has a different interaction count")
    pointer_path = _bind(run, (progress_path.parent / "checkpoint.json").relative_to(run).as_posix(), bindings)
    if read(pointer_path) != pointer:
        raise LifecycleError("Training continuation pointer differs from its final progress")
    checkpoint = progress_path.parent / str(pointer.get("file", ""))
    _bind(run, checkpoint.relative_to(run).as_posix(), bindings, pointer.get("sha256"))
    model = _bind(run, model_relative, bindings, progress.get("model_sha256"))
    if not re.fullmatch(r"[0-9a-f]{64}", str(progress.get("model_sha256", ""))):
        raise LifecycleError("Completed RL training requires a checksummed exported checkpoint")
    import torch
    exported = torch.load(model, map_location="cpu", weights_only=True)
    config = exported.get("config", {})
    from .training import producer_identity
    resolved = read(_bind(run, (progress_path.parent / "resolved.json").relative_to(run).as_posix(), bindings))
    if resolved.get("producer") != producer_identity() or resolved.get("config") != config or resolved.get("scenario_manifest") != _provider_id(run):
        raise LifecycleError("Training model/code/data provenance is stale or inconsistent")
    identity_hash = hashlib.sha256(json.dumps(resolved, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
    if pointer.get("identity_hash") != identity_hash or exported.get("identity_hash") != identity_hash:
        raise LifecycleError("Exported and continuation checkpoint identities differ")
    if (config.get("method") != method or config.get("target_steps") != steps or
        config.get("seed") != progress.get("training_seed") or config.get("scenario_manifest_hash") != _provider_id(run)):
        raise LifecycleError("Exported model does not match the actual training provenance")
    for key, expected in {"gamma": 1.0, "batch": 128, "replay_capacity": 100000,
                          "before_learning": 5000, "update_each_env_steps": 4,
                          "sync_each_env_steps": 2000}.items():
        if config.get(key) != expected:
            raise LifecycleError("RL budget/hyperparameter differs from the prespecified extended design: " + key)
    if config.get("alpha") != read(run / "train_statistics.json")["alpha"]:
        raise LifecycleError("Reward shaping constant is not the train-only calibrated value")
    if selected_config:
        for key in ("lr", "reward", "gamma"):
            if key in selected_config and config.get(key) != selected_config[key]:
                raise LifecycleError("Final model training differs from the selected shared configuration")
    return progress


def _native_audit(run, kind, public_snapshot, bindings):
    candidates = sorted((run / "audit" / kind).glob("*/receipt.json"), reverse=True)
    for path in candidates:
        result = read(path)
        if result.get("status") != PASS or result.get("source_unchanged") is not True:
            continue
        before, after = path.parent / "source_before.json", path.parent / "source_after.json"
        if not before.is_file() or not after.is_file():
            continue
        if read(before).get("files") != public_snapshot["files"] or read(after).get("files") != public_snapshot["files"]:
            continue
        if kind == "lightweight" and (result.get("native_tests", {}).get("tests_run") != 92 or
                result.get("native_tests", {}).get("status") != PASS or result.get("rank_fixture", {}).get("status") != PASS or
                result.get("frozen_model_sha256") != FROZEN_SHA256):
            continue
        if kind == "full_regression" and (set(result.get("missions", {})) != {"EACEG", "LTR-EACEG"} or
                any(x.get("status") != PASS for x in result["missions"].values())):
            continue
        # Every raw audit artifact is included, so post-freeze evidence changes fail.
        for file in path.parent.rglob("*"):
            if file.is_file() and "__pycache__" not in file.parts:
                _bind(run, file.relative_to(run).as_posix(), bindings)
        return path.relative_to(run).as_posix()
    raise LifecycleError("A current, matching native " + kind + " audit is required")


def _ranknet_training(run, replicate, receipt, model, bindings):
    import torch
    from . import ranknet
    from hap_uav_cvqkd.resources import RESOURCE_ROOT
    path = Path(receipt.get("checkpoint", "")).resolve()
    if not path.is_relative_to(run):
        raise LifecycleError("RankNet continuation checkpoint is outside this run")
    checkpoint = _bind(run, path.relative_to(run).as_posix(), bindings, receipt.get("checkpoint_sha256"))
    saved = torch.load(checkpoint, map_location="cpu", weights_only=True)
    exported = torch.load(model, map_location="cpu", weights_only=True)
    config, metadata = saved.get("config", {}), exported.get("metadata", {})
    data = {name: sha(RESOURCE_ROOT / "dataset" / name)
            for name in ("train.csv", "train.npz", "calibration.csv", "calibration.npz")}
    if (saved.get("schema") != ranknet.SCHEMA or exported.get("schema") != ranknet.SCHEMA or
        config.get("data") != data or metadata.get("source_data") != data or
        config.get("source_hash") != sha(Path(ranknet.__file__)) or config.get("max_epochs") != 50 or
        config.get("patience") != 5 or config.get("batch_queries") != 32 or config.get("lr") != .001 or
        config.get("seed") != derive_seed("ranknet-init", replicate["rep"]) % 2**32 or
        metadata.get("training_complete") is not True or metadata.get("normalization") != "train-only compact32 + missing flags"):
        raise LifecycleError("RankNet source, fixed dataset, preprocessing or training recipe is inconsistent")
    if not (saved.get("epoch", 0) >= 50 or saved.get("stale", 0) >= 5):
        raise LifecycleError("RankNet training has not reached its declared stopping condition")
    if (saved.get("epoch") != receipt.get("epochs_completed") or saved.get("best_epoch") != receipt.get("best_epoch") or
        metadata.get("best_epoch") != receipt.get("best_epoch") or receipt.get("seed") != config.get("seed")):
        raise LifecycleError("RankNet training/export receipts disagree on the completed checkpoint")


def _bind_tree(run, folder, bindings):
    for path in sorted(folder.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            _bind(run, path.relative_to(run).as_posix(), bindings)


def _runtime_evidence(run, selection, manifest, bindings):
    """Verify all27 serial profiles and bind all220 deadline attempts as diagnostics."""
    from . import runtime
    folder = run / "profiling" / "selected"
    complete = read(_bind(run, "profiling/selected/complete.json", bindings))
    identity = read(_bind(run, "profiling/selected/identity.json", bindings))
    specs = runtime._selected_specs(run)
    if (complete.get("status") != PASS or complete.get("methods") != 11 or complete.get("replicates") != 27 or
        complete.get("state_count") != 16 or complete.get("identity_sha256") != digest(identity) or
        identity.get("selection_sha256") != sha(run / "selection.json") or
        identity.get("train_statistics_sha256") != sha(run / "train_statistics.json") or
        identity.get("runtime_sha256") != sha(Path(runtime.__file__)) or
        identity.get("warmup_calls") != 100 or identity.get("replay_passes") != 3):
        raise LifecycleError("All27 selected policies need current serial100-warmup/3-pass profiling evidence")
    states = identity.get("corpus", {}).get("states", [])
    dev_roots = {entry["weather_root"] for entry in manifest["roles"]["dev"]}
    if (len(states) != 16 or {int(s["coverage_pct"]) for s in states} != set(COVERAGES) or
        {int(s["battery_stage"]) for s in states} != {0, 1, 2} or
        any(s["weather_root"] not in dev_roots for s in states)):
        raise LifecycleError("Selected runtime profiles must share the complete16-state stratified DEV corpus")
    for state in states:
        _bind(run, state["trajectory_path"], bindings, state["trajectory_sha256"])
    for spec in specs:
        target = folder / spec["method"] / f"rep{spec['rep']}"
        expected_identity = dict(runtime_identity=digest(identity), spec=spec)
        if read(_bind(run, (target / "identity.json").relative_to(run).as_posix(), bindings)) != expected_identity:
            raise LifecycleError("A selected runtime profile does not match its exact checkpoint/preprocessing")
        receipt = read(_bind(run, (target / "receipt.json").relative_to(run).as_posix(), bindings))
        if receipt.get("status") != PASS or receipt.get("warmup_calls", 0) < 100 or receipt.get("replay_passes") != 3:
            raise LifecycleError("Incomplete selected serial runtime profile")
        raw_path = _bind(run, (target / "raw_latency.csv").relative_to(run).as_posix(), bindings,
                         receipt.get("artifacts", {}).get("raw_latency.csv"))
        with raw_path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        expected_cells = {(replay, index) for replay in (1, 2, 3) for index in range(16)}
        actual_cells = [(int(row["replay_pass"]), int(row["state_index"])) for row in rows]
        if len(actual_cells) != 48 or set(actual_cells) != expected_cells or any(row["mode"] != "fixed_dev_replay" for row in rows):
            raise LifecycleError("Selected profiling raw corpus/pass coverage is incomplete")
        if runtime.summarize_latency(rows) != receipt.get("summary"):
            raise LifecycleError("Selected runtime summary differs from raw serial calls")
    _bind_tree(run, folder, bindings)
    deadline = run / "profiling" / "deadline_dev"
    ledger = read(_bind(run, "profiling/deadline_dev/complete.json", bindings))
    deadline_identity = read(_bind(run, "profiling/deadline_dev/identity.json", bindings))
    if (ledger.get("status") != "COMPLETE_DIAGNOSTIC" or ledger.get("planned_missions") != 220 or
        ledger.get("receipts") != 220 or deadline_identity.get("selection_sha256") != sha(run / "selection.json") or
        deadline_identity.get("runtime_sha256") != sha(Path(runtime.__file__)) or
        deadline_identity.get("weather_root") != manifest["roles"]["dev"][0]["weather_root"]):
        raise LifecycleError("The complete220-attempt DEV deadline diagnostic ledger is required")
    for coverage in COVERAGES:
        for budget in (10, 50, 100, 500, 1000):
            for method in METHODS:
                target = deadline / f"p{coverage}" / f"d{budget}ms" / method
                receipt = read(_bind(run, (target / "receipt.json").relative_to(run).as_posix(), bindings))
                cell = receipt.get("identity", {})
                selected_rep = next(rep for rep in selection[method]["replicates"] if rep["rep"] == 1)
                if (cell.get("method") != method or cell.get("rep") != 1 or cell.get("coverage_pct") != coverage or
                    cell.get("rep_id") != selected_rep["rep_id"] or receipt.get("budget_ms") != budget or
                    cell.get("weather_root") != manifest["roles"]["dev"][0]["weather_root"] or
                    cell.get("scenario_id") != scenario_id(manifest["roles"]["dev"][0], coverage)):
                    raise LifecycleError("Deadline attempt identity does not match the fixed DEV schedule")
                if receipt.get("status") not in ("ok", "deadline_no_valid_response", "crash"):
                    raise LifecycleError("An unrecognized deadline attempt status must be investigated")
                if receipt["status"] == "ok" and (receipt.get("mission_complete") is not True or receipt.get("key_gbit") is None):
                    raise LifecycleError("A successful deadline result must be a completed actual mission")
                for name, checksum in receipt.get("artifacts", {}).items():
                    path = (target / name).resolve()
                    if not path.is_relative_to(target):
                        raise LifecycleError("Deadline artifact escapes its attempt")
                    _bind(run, path.relative_to(run).as_posix(), bindings, checksum)
    # Failed/no-response attempts remain evidence; they are never imputed as0.
    _bind_tree(run, deadline, bindings)


def _validate_inputs(run):
    bindings = {}
    protocol_path = _bind(run, "resolved_protocol.json", bindings)
    protocol = read(protocol_path)
    if protocol.get("selected_profile") != "extended" or protocol.get("profiles", {}).get("extended") != list(METHODS):
        raise LifecycleError("Exactly the full 11-method extended profile is required")
    if protocol.get("rl", {}).get("pilot_interactions_per_config") != PILOT_STEPS or protocol["rl"].get("final_interactions_per_training_seed") != FINAL_STEPS:
        raise LifecycleError("Extended training budgets cannot be silently reduced")
    if protocol.get("scenario", {}).get("dev_seed_count") != DEV_ROOTS or protocol["scenario"].get("evaluation_seed_count") != EVALUATION_ROOTS:
        raise LifecycleError("The prespecified complete weather-root panels are required")
    if protocol.get("original_stage4") != "NOT_RUN" or protocol.get("original_heldout") != "NOT_RUN":
        raise LifecycleError("Original Stage 4 and held-out must remain excluded")
    specs = {method["id"]: method for method in protocol.get("methods", [])}
    if any(specs.get(method, {}).get("reps") != REPLICATES[method] for method in METHODS):
        raise LifecycleError("The extended replicate counts cannot be changed")
    if (protocol["scenario"].get("target_coverage_pct") != list(COVERAGES) or
        protocol["rl"].get("gamma") != 1.0 or protocol["rl"].get("final_training_seeds") != 3 or
        protocol["rl"].get("shared_candidate_mlp") != [128, 64] or
        protocol["statistics"].get("primary_reference") != "ltr_v1" or
        protocol["statistics"].get("primary_contrasts") != ["a2c", "dqn", "ppo", "d3qn"] or
        protocol["statistics"].get("multiple_testing") != "Holm" or
        protocol["statistics"].get("bootstrap_repetitions") != 10000 or
        protocol["statistics"].get("familywise_alpha") != .05 or
        protocol["runtime"].get("main") != "fixed_work_no_time_cutoff" or
        protocol["runtime"].get("warmup_calls_per_policy_min") != 100 or
        protocol["runtime"].get("dev_replay_passes") != 3):
        raise LifecycleError("The resolved extended information, runtime or statistical design differs from the approved recipe")
    # The archived protocol retains the original locator. Resolve the local
    # verified payload while preserving all 190 file and both audit checks.
    locator = Path(protocol.get("source_repository", DEFAULT_RELEASE))
    if locator.is_absolute() and locator != DEFAULT_RELEASE:
        if sha(protocol_path) != "fe92d17c1562b6406686cd316b82c7e11aad3dd4f1412a94ef91dcab5fce26e8":
            raise LifecycleError("Unknown archived source locator")
        locator = DEFAULT_RELEASE
    release = (ROOT / locator).resolve()
    if release != DEFAULT_RELEASE.resolve():
        raise LifecycleError("Unexpected native release location")
    if run.is_relative_to(release):
        raise LifecycleError("The benchmark must remain outside the read-only native repository")
    public = verify_release(release, expected_entries=190)
    installed_identity(release)
    audit_paths = {kind: _native_audit(run, kind, public, bindings) for kind in ("lightweight", "full_regression")}
    weather = read(_bind(run, "weather_verification.json", bindings))
    if weather.get("status") != PASS or weather.get("frames") != 3001 or len(weather.get("conditions", [])) != 4 or not all(
        item.get("all_frames_equal") is True for item in weather["conditions"]):
        raise LifecycleError("Exact native full-reference weather calibration verification is required")
    manifest_path = _bind(run, "seed_manifest.json", bindings)
    manifest = read(manifest_path)
    denied, exclusion_evidence = _known_seed_hashes(release)
    _validate_seed_manifest(manifest, denied)
    supplemental = validate_seed_registry(run, release)
    if supplemental is not None:
        _bind(run, "seed_manifest_validation." + supplemental["registry_sha256"] + ".json", bindings)
    for role in ("train", "smoke", "dev"):
        for entry in manifest["roles"][role]:
            _weather(run, entry, bindings)
    for entry in manifest["roles"]["evaluation"]:
        folder = run / "weather" / entry["weather_root"]
        if folder.exists() and any(folder.iterdir()):
            raise LifecycleError("Evaluation weather was generated before protocol freeze")
    evaluation = run / "missions" / "evaluation"
    if evaluation.exists() and any(evaluation.iterdir()):
        raise LifecycleError("Evaluation missions were accessed before protocol freeze")
    selection = read(_bind(run, "selection.json", bindings))
    if set(selection) != set(METHODS):
        missing = sorted(set(METHODS) - set(selection))
        raise LifecycleError("The extended selection is incomplete; missing " + ", ".join(missing))
    stats = read(_bind(run, "train_statistics.json", bindings))
    if stats.get("status") != PASS or stats.get("roots") != 4 or not stats.get("rows"):
        raise LifecycleError("Measured, train-only EACEG reward/search statistics are required")
    _panel(run, stats["rows"], "eaceg", digest({}), [1], manifest["roles"]["train"][:4], bindings)
    duration = sum(float(row["duration_s"]) for row in stats["rows"])
    positives = [float(row["key_gbit"]) for row in stats["rows"] if float(row["key_gbit"]) > 0]
    measured = {"alpha": float(np.median(positives)) if positives else 1.0,
                "ubar": sum(float(row["clear_s"]) for row in stats["rows"])/duration,
                "ebar": sum(float(row["energy_j"]) for row in stats["rows"])/duration}
    if any(stats.get(k) != v for k, v in measured.items()):
        raise LifecycleError("Reward/search constants differ from the verified train-only missions")
    screen = read(_bind(run, "development/search_screening/receipt.json", bindings))
    proxy = read(_bind(run, "development/proxy_validation/receipt.json", bindings))
    if screen.get("status") != PASS or screen.get("coverage_complete") is not True:
        raise LifecycleError("Coverage-complete fixed-state search screening is required")
    if proxy.get("status") != PASS or proxy.get("coverage_complete") is not True or proxy.get("used_for_training") is not False:
        raise LifecycleError("Independent development-only proxy validity evidence is required")
    for relative in proxy.get("per_state_results", []):
        _bind(run, relative, bindings)
    _bind_tree(run, run / "development" / "search_screening", bindings)
    _bind_tree(run, run / "development" / "proxy_validation", bindings)
    gates = read(_bind(run, "development/ranknet_gate_grid.json", bindings))
    if len(gates) != 3 or any([g.get("target_override_fraction") for g in replicate] != [0, .25, .5, .75, 1] for replicate in gates):
        raise LifecycleError("All five RankNet gate fractions must be calibrated for all three models")
    trials_by_method = {}
    for method, entry in selection.items():
        config_id = _clean_config(entry.get("config"))
        if method in ("ltr_v1", "eaceg") and entry["config"] != {}:
            raise LifecycleError("Native frozen policies cannot acquire benchmark tuning parameters")
        if method == "ranknet" and "threshold" in entry["config"]:
            raise LifecycleError("Per-replicate RankNet thresholds belong to preprocessing, not the shared config ID")
        replicas = entry.get("replicates", [])
        if sorted(rep.get("rep") for rep in replicas) != list(range(1, REPLICATES[method]+1)):
            raise LifecycleError("Missing final replicate for " + method)
        if len({rep.get("rep_id") for rep in replicas}) != REPLICATES[method] or any(not re.fullmatch(r"[0-9a-f]{64}", str(rep.get("rep_id", ""))) for rep in replicas):
            raise LifecycleError("Final replicate identities must be distinct checksums")
        final_seeds = []
        for rep in replicas:
            if method in RL:
                progress = _training(run, rep.get("training_receipt"), rep.get("model_path"), method, FINAL_STEPS, bindings, entry["config"])
                if sha(_path(run, rep["model_path"])) != rep["rep_id"]:
                    raise LifecycleError("RL replicate ID must identify its exact exported model")
                final_seeds.append(progress["training_seed"])
                if progress["training_seed"] != derive_seed("training", method, rep["rep"]) % 2**32:
                    raise LifecycleError("Final training seeds differ from their predeclared initialization mapping")
            elif method == "ranknet":
                model = _bind(run, rep.get("model_path"), bindings)
                receipt = read(_bind(run, rep.get("training_receipt"), bindings))
                if receipt.get("status") != "ok" or receipt.get("model_sha256") != sha(model) or receipt.get("max_epochs") != 50:
                    raise LifecycleError("RankNet must have three completed verified training fits")
                _ranknet_training(run, rep, receipt, model, bindings)
                gate_index = [0, .25, .5, .75, 1].index(entry["config"]["target_override_fraction"])
                if rep.get("threshold") != gates[rep["rep"]-1][gate_index]["threshold"]:
                    raise LifecycleError("RankNet deployment threshold differs from its calibrated DEV gate")
                expected_id = digest(dict(model_sha256=sha(model), threshold=rep.get("threshold")))
                if expected_id != rep["rep_id"]:
                    raise LifecycleError("RankNet replicate preprocessing identity changed")
                final_seeds.append(receipt["seed"])
            elif rep.get("model_path") is not None:
                raise LifecycleError("Fixed/search policies cannot silently substitute learned checkpoints")
            if method == "ltr_v1" and rep["rep_id"] != FROZEN_SHA256:
                raise LifecycleError("The proposed method must retain the exact frozen V1 checkpoint")
        if final_seeds and len(set(final_seeds)) != 3:
            raise LifecycleError("All three training initializations must be independent")
        trials = []
        paths = entry.get("development_trials", [])
        if not paths or len(set(paths)) != len(paths):
            raise LifecycleError("A method needs distinct complete development trial receipts")
        for relative in paths:
            trial = read(_bind(run, relative, bindings))
            if trial.get("status") != "complete" or trial.get("method") != method or trial.get("config_id") != _clean_config(trial.get("config")):
                raise LifecycleError("Invalid development trial identity/status")
            expected_reps = [1] if method in RL else list(range(1, REPLICATES[method]+1))
            metrics = _panel(run, trial.get("rows", []), method, trial["config_id"], expected_reps, manifest["roles"]["dev"], bindings)
            if any(trial.get(key) != value for key, value in metrics.items()):
                raise LifecycleError("Development yield/P99 differ from verified raw missions")
            if method in RL:
                training_path = trial.get("training_receipt")
                model_paths = trial.get("model_paths", [])
                if len(model_paths) != 1:
                    raise LifecycleError("Each RL pilot trial must bind its actual trained model")
                progress = _training(run, training_path, model_paths[0], method, PILOT_STEPS, bindings, trial["config"])
                if trial.get("training") is not None and trial["training"] != progress:
                    raise LifecycleError("Embedded pilot progress differs from its actual receipt")
            trials.append(trial)
        if method in RL:
            combos = {(trial["config"].get("lr"), trial["config"].get("reward")) for trial in trials}
            if len(trials) != 4 or combos != {(lr, reward) for lr in (1e-4, 3e-4) for reward in ("terminal", "potential")}:
                raise LifecycleError("All four prespecified 100k RL pilot configurations are required")
        elif method in SEARCH:
            if not 1 <= len(trials) <= 4 or sorted(digest(t["config"]) for t in trials) != sorted(digest(c) for c in screen.get("selected", {}).get(method, [])):
                raise LifecycleError("Full search trials must match the screened configurations")
        elif method == "ranknet":
            if len(trials) != 5 or {t["config"].get("target_override_fraction") for t in trials} != {0, .25, .5, .75, 1}:
                raise LifecycleError("RankNet requires all five gate configurations on all three dev replicates")
        elif len(trials) != 1:
            raise LifecycleError("Native policies have exactly one fixed development configuration")
        chosen = _choose(trials)
        if chosen["config_id"] != config_id or (entry.get("selected_trial") is not None and chosen.get("trial_id") != entry["selected_trial"]):
            raise LifecycleError("Selected configuration violates the prespecified P99/yield/tie-break rule")
        trials_by_method[method] = [t["config_id"] for t in trials]
    _runtime_evidence(run, selection, manifest, bindings)
    return dict(profile="extended", methods=list(METHODS), selected=selection,
        seed_manifest_sha256=sha(manifest_path), seed_manifest=manifest,
        source_repository=str(release), public_snapshot_sha256=public["snapshot_sha256"],
        frozen_model_sha256=FROZEN_SHA256, audit_receipts=audit_paths, source_identity=_source_identity(),
        artifact_sha256=bindings, development_configurations=trials_by_method,
        statistics=protocol["statistics"],
        contrasts=[dict(reference="ltr_v1", comparator=m) for m in ("a2c", "dqn", "ppo", "d3qn")],
        selection_rule="P99<=1000ms: maximum equal-coverage Gbit, then P99, config ID; otherwise minimum P99, yield, config ID",
        failure_policy="Preserve failures/attempts; retry infrastructure only with same seeds; no zero imputation or method dropping",
        scope="Fresh independent legacy planning benchmark; original Stage4 and heldout remain NOT_RUN",
        protocol_id_scope="SHA256 of canonical immutable core before protocol_id and plan_sha256 are appended")


def _plan(core):
    rows = []
    entries = core["seed_manifest"]["roles"]["evaluation"]
    for entry in entries:
        for coverage_index, coverage in enumerate(COVERAGES):
            environment_id = scenario_id(entry, coverage)
            offset = ((entry["index"] - 1) * len(COVERAGES) + coverage_index) % len(METHODS)
            order = METHODS[offset:] + METHODS[:offset]
            for method in order:
                selected = core["selected"][method]
                replicas = sorted(selected["replicates"], key=lambda rep: digest(["balanced-replicate-order", entry["weather_root"], coverage, method, rep["rep"]]))
                for rep in replicas:
                    row = dict(env_index=entry["index"], coverage_pct=coverage, method=method, rep=rep["rep"],
                        protocol_id=core["protocol_id"], weather_root=entry["weather_root"],
                        scenario_id=environment_id, config_id=digest(selected["config"]), rep_id=rep["rep_id"])
                    row.update({field: "" for field in RESULT_FIELDS})
                    rows.append(row)
    expected = EVALUATION_ROOTS * len(COVERAGES) * sum(REPLICATES.values())
    if len(rows) != expected:
        raise LifecycleError("Evaluation schedule has an unexpected mission count")
    return rows


def _plan_bytes(rows):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=PLAN_FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def freeze_protocol(run_dir):
    """Validate the completed extended study, then atomically seal one final panel."""
    run = Path(run_dir).resolve()
    lock_path = run / "protocol.lock.json"
    if lock_path.exists():
        return verify_lock(run)
    core = _validate_inputs(run)
    protocol_id = digest(core)
    core["protocol_id"] = protocol_id
    plan = _plan_bytes(_plan(core))
    plan_path = run / "plan.csv"
    if plan_path.exists():
        if plan_path.read_bytes() != plan:
            raise LifecycleError("An existing final schedule differs; it cannot be overwritten")
    else:
        _write_new_bytes(plan_path, plan)
    core["plan_sha256"] = sha(plan_path)
    _write_new_bytes(lock_path, canonical(core) + b"\n")
    return verify_lock(run)


def verify_lock(run_dir):
    """Fail before evaluation/resume if code, evidence, model or schedule changed."""
    run = Path(run_dir).resolve()
    lock_path = run / "protocol.lock.json"
    if not lock_path.is_file():
        raise LifecycleError("The extended protocol is not frozen")
    lock = read(lock_path)
    core = {k: v for k, v in lock.items() if k not in ("protocol_id", "plan_sha256")}
    if lock.get("protocol_id") != digest(core) or lock.get("profile") != "extended" or lock.get("methods") != list(METHODS):
        raise LifecycleError("Protocol core identity/profile changed")
    if lock.get("source_identity") != _source_identity():
        raise LifecycleError("Benchmark source/design/dependency identity changed after freeze")
    if sha(_path(run, "seed_manifest.json")) != lock.get("seed_manifest_sha256"):
        raise LifecycleError("Fresh seed mapping changed after freeze")
    for relative, expected in lock.get("artifact_sha256", {}).items():
        if sha(_path(run, relative)) != expected:
            raise LifecycleError("Frozen evidence/model changed: " + relative)
    release = Path(lock["source_repository"])
    if verify_release(release, expected_entries=190)["snapshot_sha256"] != lock.get("public_snapshot_sha256"):
        raise LifecycleError("Public frozen source changed after freeze")
    installed_identity(release)
    plan_path = _path(run, "plan.csv")
    if sha(plan_path) != lock.get("plan_sha256") or plan_path.read_bytes() != _plan_bytes(_plan(lock)):
        raise LifecycleError("Final mission schedule changed after freeze")
    return lock
