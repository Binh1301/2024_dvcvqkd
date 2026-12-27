"""Serial CPU latency measurements on paired, observed EACEG states.

Each method runs alone in a fresh spawned process after the caller has joined
its mission workers. One 100-call warm-up per method is shared by all cases;
three passes over up to 12 fixed states per root/coverage provide raw timing
samples. These repeats are not independent performance observations.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict
import csv
import importlib
import multiprocessing as mp
import os
from pathlib import Path
import time

import numpy as np

from hap_uav_cvqkd.resources import config
from hap_benchmark.environment import PolicyObservation, ReadOnlySnapshot
from hap_benchmark.io import atomic_json, csv_write, derive_seed, digest, peak_rss_bytes, read, sha
from hap_benchmark.runtime import hardware, validate_record

STATE_RECIPE = "paired-eaceg-four-battery-bands-three-positions-plus-generator-branch-v1"
WARMUP_CALLS = 100
REPLAY_PASSES = 3
MAX_STATES = 12


def _methods():
    from .planners import METHODS
    return tuple(METHODS)


def _make(method, seed, statistics):
    from .planners import make
    return make(method, seed, statistics)


def _inside(root, value):
    path = Path(value).resolve()
    if not path.is_relative_to(root):
        raise ValueError("CPU profiling may read only this new study's artifacts")
    if not path.is_file():
        raise ValueError("Missing CPU mission/weather artifact: " + str(path))
    return path


def _select_slots(remaining, dense, energy):
    """Choose by battery/time/generator branch, never by yield or latency."""
    rho = np.asarray(remaining[:-1], float) / float(energy)
    if not len(rho):
        raise ValueError("No executed native EACEG states for paired profiling")
    selected = set()
    for band in range(4):
        lo, hi = band / 4, (band + 1) / 4
        ids = np.flatnonzero((rho >= lo) & (rho < hi if band < 3 else rho <= hi))
        if len(ids):
            selected.update(int(ids[int(round(i))]) for i in np.linspace(0, len(ids) - 1, min(3, len(ids))))
    if len(selected) < min(MAX_STATES, len(rho)):
        for slot in np.linspace(0, len(rho) - 1, min(MAX_STATES, len(rho)), dtype=int):
            if len(selected) < min(MAX_STATES, len(rho)):
                selected.add(int(slot))
    if dense is not None:
        dense = np.asarray(dense, bool)
        if dense.shape != rho.shape:
            raise ValueError("Trajectory generator flags have the wrong length")
        for flag in (False, True):
            candidates = np.flatnonzero(dense == flag)
            if not len(candidates) or any(bool(dense[j]) == flag for j in selected):
                continue
            chosen = int(candidates[len(candidates) // 2])
            if len(selected) >= MAX_STATES:
                # Keep every already represented battery band when possible.
                counts = defaultdict(int)
                for j in selected:
                    counts[min(3, int(rho[j] * 4))] += 1
                removable = [j for j in selected if counts[min(3, int(rho[j] * 4))] > 1]
                replace = min(removable or selected, key=lambda j: (abs(j - chosen), j))
                selected.remove(replace)
            selected.add(chosen)
    return sorted(selected)


def _case_states(case):
    cfg = config()
    with np.load(case["trajectory_path"], allow_pickle=False) as source:
        q = source["q"].copy()
        remaining = source["remaining"].copy()
        actual = source["actual"].copy()
        headings = source["headings"].copy() if "headings" in source else None
        dense = source["dense"].copy() if "dense" in source else None
    K = len(q) - 1
    if K < 1 or q.shape != (K + 1, 2) or remaining.shape != (K + 1,) or actual.shape != (K + 1,):
        raise ValueError("Paired native EACEG trajectory arrays are inconsistent")
    if not np.isfinite(q).all() or not np.isfinite(remaining).all() or not np.isin(actual, (0, 1)).all():
        raise ValueError("Unresolved native profiling history")
    if headings is None:
        headings = [0.0]
        for movement in np.diff(q, axis=0):
            headings.append(float(np.arctan2(movement[1], movement[0]))
                            if np.linalg.norm(movement) > 1e-10 else headings[-1])
        headings = np.asarray(headings)
    if headings.shape != (K + 1,):
        raise ValueError("Native heading history length mismatch")
    clear = np.r_[0, np.cumsum(actual[1:] == 0)]
    tape = np.load(case["tape_path"], mmap_mode="r", allow_pickle=False)
    if tape.ndim != 3 or tape.shape[1:] != (50, 50) or len(tape) <= K or tape.dtype != np.uint8:
        raise ValueError("Resolved native weather tape is missing")
    states = []
    for slot in _select_slots(remaining, dense, cfg.energy_j):
        current = ReadOnlySnapshot(tape[slot], slot * cfg.dt_s, cfg)
        obs = PolicyObservation(q[slot], float(remaining[slot]), float(headings[slot]), slot,
                                int(clear[slot]), current, cfg)
        descriptor = dict(slot=slot, q=q[slot].tolist(), remaining_j=float(remaining[slot]),
                          heading_rad=float(headings[slot]), past_clear_slots=int(clear[slot]),
                          current_mask_sha256=__import__("hashlib").sha256(current.mask.tobytes()).hexdigest())
        descriptor["state_id"] = digest(descriptor)[:24]
        descriptor["battery_fraction"] = float(remaining[slot] / cfg.energy_j)
        descriptor["dense_hint"] = None if dense is None else bool(dense[slot])
        states.append((descriptor, obs))
    return states


def _cases(root, rows):
    methods = set(_methods())
    grouped = defaultdict(dict)
    for row in rows:
        if row.get("status", "ok") != "ok" or row["method"] not in methods:
            continue
        key = (int(row["env_index"]), int(row["coverage_pct"]))
        if row["method"] in grouped[key]:
            raise ValueError("Duplicate successful CPU mission cell")
        grouped[key][row["method"]] = row
    cases, omitted = [], []
    for (env, coverage), values in sorted(grouped.items()):
        if set(values) != methods:
            omitted.append(dict(env_index=env, coverage_pct=coverage, missing=sorted(methods - set(values))))
            continue
        if "eaceg" not in values:
            raise ValueError("Paired profiling requires the native EACEG reference trajectory")
        reference = values["eaceg"]
        tape = _inside(root, reference["tape_path"])
        if any(_inside(root, value["tape_path"]) != tape for value in values.values()):
            raise ValueError("Methods do not share the same profiling weather tape")
        trajectory = _inside(root, reference["trajectory_path"])
        cases.append(dict(env_index=env, coverage_pct=coverage, tape_path=str(tape),
            trajectory_path=str(trajectory), trajectory_sha256=sha(trajectory), tape_sha256=sha(tape),
            rng_seeds={method: int(value["rng_seed"]) for method, value in sorted(values.items())}))
    if not cases:
        raise ValueError("No complete paired CPU cases; missing cells cannot be filled with zeros")
    return cases, omitted


def _summarize(samples):
    raw = np.asarray([row["latency_ns"] for row in samples], np.int64)
    if not len(raw):
        raise ValueError("No measured CPU policy calls")
    median, p95, p99, maximum = np.quantile(raw, [.5, .95, .99, 1]) / 1e6
    misses = int(np.sum(raw > 1_000_000_000))
    return dict(mean_ms=float(raw.mean() / 1e6), median_ms=float(median), p95_ms=float(p95),
                p99_ms=float(p99), max_ms=float(maximum), miss_1s=misses / len(raw),
                miss_1s_count=misses, sample_count=len(raw))


def _receipt(folder, identity):
    path = folder / "receipt.json"
    if not path.exists():
        return None
    receipt = read(path)
    if receipt["identity"] != identity or receipt.get("status") != "CURRENTLY_VERIFIED_PASS":
        raise ValueError("CPU profiling resume identity or status differs")
    for name, checksum in receipt["artifacts"].items():
        if sha(folder / name) != checksum:
            raise ValueError("CPU profiling raw artifact was changed")
    return receipt


def _profile_method(root, method, cases, statistics, study_identity):
    """Called inside one fresh method worker; deliberately no mission pool here."""
    root = Path(root)
    method_folder = root / "profiling" / method
    identities = [dict(study_identity=study_identity, method=method, case=case) for case in cases]
    results = []
    pending = []
    for case, identity in zip(cases, identities):
        folder = method_folder / f"e{case['env_index']:03d}_p{case['coverage_pct']}"
        stored = _receipt(folder, identity)
        if stored is None:
            pending.append((case, identity, folder))
        else:
            results.append(stored["row"])
    if not pending:
        return results
    warm_states = []
    # Cover the available paired corpus in deterministic case order. Snapshot
    # reconstruction is outside policy timing and exposes no future frame.
    for case in cases:
        warm_states.extend(_case_states(case))
    cold_begin = time.perf_counter_ns()
    resident = _make(method, derive_seed("cpu-profile-cold", method), statistics)
    cold_start_ns = time.perf_counter_ns() - cold_begin
    del resident
    warm_begin = time.perf_counter_ns()
    for index in range(WARMUP_CALLS):
        _, obs = warm_states[index % len(warm_states)]
        policy = _make(method, derive_seed("cpu-profile-warmup", method, index), statistics)
        validate_record(obs, policy.act(obs))
    warm_elapsed_ns = time.perf_counter_ns() - warm_begin
    for case, identity, folder in pending:
        states = _case_states(case)
        corpus_id = digest([item[0] for item in states])
        samples = []
        for replay in range(REPLAY_PASSES):
            for state_index, (descriptor, obs) in enumerate(states):
                seed = derive_seed("cpu-controlled-profile-v1", case["rng_seeds"][method], method,
                                   case["env_index"], case["coverage_pct"], replay, descriptor["state_id"])
                # Constructor/model-load work is excluded; each call uses its
                # own deterministic RNG stream and no preceding warm-up state.
                policy = _make(method, seed, statistics)
                began = time.perf_counter_ns()
                record = policy.act(obs)
                action = validate_record(obs, record)
                elapsed = time.perf_counter_ns() - began
                if action is None:
                    raise ValueError("A paired executed EACEG state unexpectedly has no physical action")
                samples.append(dict(sample_index=len(samples) + 1, replay_pass=replay + 1,
                    state_index=state_index, state_id=descriptor["state_id"], slot=obs.slot,
                    battery_fraction=descriptor["battery_fraction"],
                    dense=int(record.get("dense_search_used", record.get("dense_search", False))),
                    latency_ns=elapsed, action_id=int(action), rng_seed=seed))
        folder.mkdir(parents=True, exist_ok=True)
        csv_write(folder / "raw.csv", samples)
        atomic_json(folder / "corpus.json", dict(state_recipe=STATE_RECIPE, corpus_id=corpus_id,
                    states=[item[0] for item in states]), immutable=True)
        summary = _summarize(samples)
        row = dict(env_index=case["env_index"], coverage_pct=case["coverage_pct"], method=method,
            status="CURRENTLY_VERIFIED_PASS", **summary, state_count=len(states), replay_passes=REPLAY_PASSES,
            peak_rss_bytes=peak_rss_bytes(), raw_path=str((folder / "raw.csv").resolve()), corpus_id=corpus_id,
            warmup_calls_per_method=WARMUP_CALLS, warmup_scope="once per method worker",
            cold_start_ns=cold_start_ns, warmup_elapsed_ns=warm_elapsed_ns,
            timing_mode="controlled_paired_state_replay", independent_performance_samples=False)
        receipt = dict(status="CURRENTLY_VERIFIED_PASS", identity=identity, row=row,
            artifacts={name: sha(folder / name) for name in ("raw.csv", "corpus.json")},
            hardware=hardware(), memory_scope="fresh-method-process peak working set including corpus and model",
            cold_start_scope="resident model construction outside online timer",
            parallel_mission_workers="caller must join workload pool before invoking profile")
        atomic_json(folder / "receipt.json", receipt, immutable=True)
        results.append(row)
    return sorted(results, key=lambda row: (row["env_index"], row["coverage_pct"]))


def _child(connection, root, method, cases, statistics, study_identity):
    try:
        rows = _profile_method(Path(root), method, cases, statistics, study_identity)
        connection.send(dict(ok=True, rows=rows))
    except BaseException as exc:
        connection.send(dict(ok=False, error=repr(exc)))
    finally:
        connection.close()


def _fresh_method(root, method, cases, statistics, study_identity):
    context = mp.get_context("spawn")
    parent, child = context.Pipe()
    worker = context.Process(target=_child, args=(child, str(root), method, cases, statistics, study_identity))
    worker.start(); child.close()
    try:
        # Finite poll intervals let process failure surface instead of waiting
        # forever for a pipe that can no longer deliver a receipt.
        while not parent.poll(1):
            if not worker.is_alive():
                raise RuntimeError("CPU profiling worker exited without a result")
        result = parent.recv()
        if not result["ok"]:
            raise RuntimeError("CPU profiling failed for " + method + ": " + result["error"])
        return result["rows"]
    finally:
        parent.close()
        worker.join()


def profile(root: Path, rows: list[dict], stats: dict) -> list[dict]:
    """Run serial controlled profiling AFTER all parallel mission workers stop.

    Returned rows are paired by ``env_index,coverage_pct`` across all methods.
    Incomplete mission cases are explicitly omitted, not treated as zeros.
    """
    from filelock import FileLock
    root = Path(root).resolve()
    cases, omitted = _cases(root, rows)
    methods = _methods()
    sources = {"profiling.py": sha(Path(__file__))}
    planners = Path(__file__).with_name("planners.py")
    if planners.exists():
        sources["planners.py"] = sha(planners)
    identity = dict(schema="cpu-paired-serial-profiling-v1", sources=sources, cases=cases,
        methods=list(methods), statistics=stats, state_recipe=STATE_RECIPE,
        warmup_calls_per_method=WARMUP_CALLS, replay_passes=REPLAY_PASSES, max_states=MAX_STATES)
    folder = root / "profiling"
    folder.mkdir(parents=True, exist_ok=True)
    with FileLock(str(folder / "profiling.lock"), timeout=0):
        atomic_json(folder / "identity.json", identity, immutable=True)
        results = []
        for method in methods:
            results.extend(_fresh_method(root, method, cases, stats, digest(identity)))
        csv_write(folder / "summary.csv", results)
        atomic_json(folder / "complete.json", dict(status="CURRENTLY_VERIFIED_PASS", identity=digest(identity),
            paired_cases=len(cases), methods=len(methods), measured_cells=len(results), omitted_cases=omitted,
            independent_performance_samples=False, workers="one fresh method process at a time"), immutable=True)
    return results
