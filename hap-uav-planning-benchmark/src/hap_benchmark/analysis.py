"""Paired-root analysis of actual missions; incomplete runs stay descriptive.

The supplied study.py and timing.py are loaded unchanged. Their schema checks
are necessary, not a substitute for the simulator/provenance audit. Nothing
here generates weather, reads a seed roster, or evaluates a new trajectory.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import csv
from functools import lru_cache
import gzip
import importlib.util
import json
import math
from pathlib import Path
import sys
from typing import Any

import numpy as np

from .io import ROOT, atomic_json, csv_write, digest, read, sha


@lru_cache(maxsize=1)
def design_modules():
    """Import the immutable kit by its path, without shadowing generic modules."""
    directory = ROOT / "design"
    def load(name, filename):
        spec = importlib.util.spec_from_file_location(name, directory / filename)
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot import supplied design: {filename}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    study = load("hap_benchmark_design_study", "study.py")
    old = sys.modules.get("study")
    sys.modules["study"] = study
    try:
        timing = load("hap_benchmark_design_timing", "timing.py")
    finally:
        if old is None:
            sys.modules.pop("study", None)
        else:
            sys.modules["study"] = old
    return study, timing


def _table(path: Path, rows: list[dict], fields=()):
    """Empty output is a header-only table, never a fabricated zero row."""
    if rows:
        csv_write(path, rows)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(path.suffix + ".tmp")
        with temp.open("w", encoding="utf-8", newline="") as stream:
            csv.writer(stream).writerow(list(fields))
        temp.replace(path)


def _number(value):
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def _key(row):
    return tuple(str(row.get(x, "")) for x in ("env_index", "coverage_pct", "method", "rep"))


def _valid_rows(rows, study):
    """Retain failures in the ledger and exclude every duplicate, not just one."""
    duplicates = Counter(_key(row) for row in rows)
    good, excluded = [], []
    for row in rows:
        reasons = []
        if duplicates[_key(row)] != 1:
            reasons.append("duplicate_cell")
        if row.get("status") != "ok":
            reasons.append("status_" + str(row.get("status", "missing")))
        for field in study.FIELDS:
            if row.get(field) is None or not str(row[field]).strip():
                reasons.append("empty_" + field)
        for field in ("key_gbit", "energy_j", "duration_s", "clear_s", "violations"):
            value = _number(row.get(field))
            if value is None or value < 0:
                reasons.append("invalid_" + field)
        if _number(row.get("violations")) not in (0, None):
            reasons.append("constraint_violation")
        duration, clear, key = (_number(row.get(k)) for k in ("duration_s", "clear_s", "key_gbit"))
        if duration is not None and clear is not None:
            if clear > duration + 1e-8:
                reasons.append("clear_exceeds_duration")
            if clear == 0 and key not in (0, None):
                reasons.append("key_without_clear")
        try:
            if int(row["env_index"]) < 1 or int(row["coverage_pct"]) not in study.COVER:
                reasons.append("invalid_environment_identifier")
            if row["method"] not in study.METHOD or not 1 <= int(row["rep"]) <= study.METHOD[row["method"]]["reps"]:
                reasons.append("invalid_method_or_replicate")
        except (KeyError, ValueError):
            reasons.append("invalid_cell_identifier")
        if reasons:
            excluded.append(dict(**row, analysis_exclusion=";".join(dict.fromkeys(reasons))))
        else:
            good.append(row)
    return good, excluded


def _descriptive(rows, study):
    """Replicate-balanced per-coverage summaries, with explicit partial counts."""
    groups = defaultdict(list)
    for row in rows:
        groups[row["method"], int(row["coverage_pct"]), int(row["env_index"])].append(row)
    means, replicates, root_values = [], [], {}
    methods = [a for a in study.METHOD if any(k[0] == a for k in groups)]
    for method in methods:
        expected = study.METHOD[method]["reps"]
        for coverage in study.COVER:
            cells = {e: rr for (a, c, e), rr in groups.items() if a == method and c == coverage}
            if not cells:
                continue
            values = np.array([np.mean([float(x["key_gbit"]) for x in rr]) for rr in cells.values()])
            means.append(dict(method=method, coverage=coverage, n_roots=len(cells), reps=expected,
                              mean_gbit=float(values.mean()), sd_across_roots=float(values.std(ddof=1)) if len(values) > 1 else "NA",
                              ci_lo="NA", ci_hi="NA", complete_replicate_roots=sum(len(rr) == expected for rr in cells.values()),
                              root_ids=json.dumps(sorted(cells)), inference="descriptive_only"))
        roots = sorted({e for a, _, e in groups if a == method})
        complete = {}
        for e in roots:
            cells = [groups.get((method, c, e), []) for c in study.COVER]
            if all(len(rr) == expected for rr in cells):
                complete[e] = float(np.mean([np.mean([float(x["key_gbit"]) for x in rr]) for rr in cells]))
                root_values[method, e] = complete[e]
        if complete:
            values = np.asarray(list(complete.values()))
            means.append(dict(method=method, coverage="macro", n_roots=len(values), reps=expected,
                              mean_gbit=float(values.mean()), sd_across_roots=float(values.std(ddof=1)) if len(values) > 1 else "NA",
                              ci_lo="NA", ci_hi="NA", complete_replicate_roots=len(values),
                              root_ids=json.dumps(sorted(complete)), inference="descriptive_only"))
        for rep in range(1, expected + 1):
            rr = [x for x in rows if x["method"] == method and int(x["rep"]) == rep]
            if rr:
                replicates.append(dict(method=method, kind=study.METHOD[method]["kind"], rep=rep,
                                       completed_cells=len(rr), mean_gbit=float(np.mean([float(x["key_gbit"]) for x in rr])),
                                       inference="descriptive_unbalanced_cells"))
    return means, replicates, root_values


def _root_differences(root_values):
    result = []
    for ref in ("ltr_v1", "eaceg"):
        for (method, root), value in sorted(root_values.items()):
            if method != ref and (ref, root) in root_values:
                result.append(dict(reference=ref, comparator=method, env_index=root,
                                   reference_gbit=root_values[ref, root], comparator_gbit=value,
                                   delta_gbit=root_values[ref, root] - value))
    return result


def _sensitivity(profile, data, study):
    """Root bootstrap and sign test are sensitivity analyses, not extra primaries."""
    from scipy.stats import binomtest, skew
    n = study.N
    rng = np.random.default_rng(study.SPEC["statistics"]["bootstrap_rng_seed"])
    idx = rng.integers(0, n, size=(study.SPEC["statistics"]["bootstrap_repetitions"], n))
    def ci(values):
        return tuple(float(x) for x in np.quantile(np.asarray(values)[idx].mean(1), [.025, .975]))
    reference = np.array([np.mean([data[e, c, "ltr_v1", 1] for c in study.COVER]) for e in range(1, n + 1)])
    leave_out, signs = [], []
    for method in study.PROFILES[profile]:
        count = study.METHOD[method]["reps"]
        arr = np.array([[[data[e, c, method, r] for r in range(1, count + 1)] for c in study.COVER] for e in range(1, n + 1)])
        if count > 1:
            for omitted in range(count):
                z = np.delete(arr, omitted, axis=2).mean((1, 2))
                lo, hi = ci(z)
                dl, dh = ci(reference - z)
                leave_out.append(dict(method=method, kind=study.METHOD[method]["kind"], omitted_rep=omitted + 1,
                                      n_roots=n, mean_gbit=float(z.mean()), ci_lo=lo, ci_hi=hi,
                                      delta_v1_minus_method_gbit=float(np.mean(reference - z)), delta_ci_lo=dl, delta_ci_hi=dh,
                                      inference="checkpoint_or_search_stream_sensitivity"))
        if method in study.SPEC["statistics"]["primary_contrasts"]:
            d = reference - arr.mean((1, 2))
            positive, negative = int(np.count_nonzero(d > 0)), int(np.count_nonzero(d < 0))
            total = positive + negative
            signs.append(dict(comparator=method, n_roots=n, positive=positive, ties=n - total, negative=negative,
                              p_sign_two_sided=float(binomtest(positive, total, .5).pvalue) if total else "undefined_all_ties",
                              min_difference_gbit=float(d.min()), max_difference_gbit=float(d.max()),
                              sd_difference_gbit=float(d.std(ddof=1)),
                              skew_difference=float(skew(d, bias=False)) if np.ptp(d) > 0 else "undefined_zero_variance",
                              inference="supplementary_sensitivity_unadjusted"))
    return leave_out, signs


def _safe_artifact(run_dir, path):
    path = Path(path)
    full = path.resolve() if path.is_absolute() else (run_dir / path).resolve()
    if not full.is_relative_to(run_dir.resolve()):
        raise ValueError("Mission artifact escapes its run directory")
    return full


def trajectory_path(run_dir, row, split):
    run_dir = Path(run_dir)
    for key in ("trajectory_path", "trajectory_npz", "raw_path"):
        if row.get(key):
            return _safe_artifact(run_dir, row[key])
    if not row.get("cell_id"):
        raise ValueError("Missing cell_id/trajectory_path")
    return _safe_artifact(run_dir, Path("missions") / split / row["cell_id"] / "trajectory.npz")


def read_trajectory(path):
    with np.load(path, allow_pickle=False) as saved:
        qkey = "q" if "q" in saved else "q_xy"
        akey = "actual" if "actual" in saved else "actual_blockage"
        q, actual = np.asarray(saved[qkey], float), np.asarray(saved[akey])
        initial_mask = np.array(saved["initial_cloud_mask"], copy=True) if "initial_cloud_mask" in saved else None
    if q.ndim != 2 or q.shape[1] != 2 or not len(q) or not np.isfinite(q).all():
        raise ValueError("Invalid saved UAV positions")
    if actual.ndim != 1:
        raise ValueError("Invalid saved blockage dimensions")
    if len(actual) == len(q) - 1:
        actual = np.concatenate(([0], actual))  # ignored initial marker, no missing slot reconstructed
    if len(actual) != len(q) or not np.isin(actual[1:], [0, 1]).all():
        raise ValueError("Invalid saved blockage history")
    return q, actual, initial_mask


def _common_duration(run_dir, rows, split, confirmatory, study):
    """Re-evaluate both actual prefixes using the original complete-prefix API."""
    from hap_uav_cvqkd.qkd import terminal_key
    lookup = {_key(row): row for row in rows}
    results, missing = [], []
    @lru_cache(maxsize=256)
    def verified_file(path_text):
        path = Path(path_text)
        receipt = read(path.parent / "receipt.json")
        checksum = receipt.get("artifacts", {}).get(path.name)
        if receipt.get("status") != "ok" or not checksum or sha(path) != checksum:
            raise ValueError("Saved trajectory has no successful matching artifact receipt")
        return checksum
    @lru_cache(maxsize=128)
    def prefix_bits(path_text, slots):
        q, actual, _ = read_trajectory(Path(path_text))
        if not 0 <= slots <= len(q) - 1:
            raise ValueError("Prefix exceeds saved actual trajectory")
        return float(terminal_key(q[:slots + 1], actual[:slots + 1])[0]) / 1e9
    dt = float(study.SPEC["check_against_repository"]["slot_s"])
    for row in rows:
        if row["method"] == "ltr_v1":
            continue
        counterpart = lookup.get((row["env_index"], row["coverage_pct"], "ltr_v1", "1"))
        if counterpart is None:
            continue
        try:
            left, right = trajectory_path(run_dir, counterpart, split), trajectory_path(run_dir, row, split)
            if not left.exists() or not right.exists():
                raise FileNotFoundError("Saved trajectory missing")
            left_hash, right_hash = verified_file(str(left)), verified_file(str(right))
            kleft, kright = float(counterpart["duration_s"]) / dt, float(row["duration_s"]) / dt
            if abs(kleft - round(kleft)) > 1e-6 or abs(kright - round(kright)) > 1e-6:
                raise ValueError("Mission duration is not an integer number of native slots")
            k = min(round(kleft), round(kright))
            v1, other = prefix_bits(str(left), k), prefix_bits(str(right), k)
            full_delta = float(counterpart["key_gbit"]) - float(row["key_gbit"])
            results.append(dict(env_index=row["env_index"], coverage_pct=row["coverage_pct"], comparator=row["method"], rep=row["rep"],
                                common_slots=k, common_duration_s=k * dt, reference_common_gbit=v1, comparator_common_gbit=other,
                                delta_common_gbit=v1 - other, delta_full_gbit=full_delta,
                                delta_full_minus_common_gbit=full_delta - (v1 - other),
                                reference_trajectory_sha256=left_hash, comparator_trajectory_sha256=right_hash,
                                interpretation="includes_finite_size_reestimation_effects"))
        except (OSError, ValueError, KeyError, AssertionError) as exc:
            missing.append(dict(cell_id=row.get("cell_id"), key=list(_key(row)), reason=str(exc)))
    summaries = []
    grouped = defaultdict(list)
    for x in results:
        grouped[x["comparator"], int(x["env_index"]), int(x["coverage_pct"])].append(x)
    rng = np.random.default_rng(study.SPEC["statistics"]["bootstrap_rng_seed"])
    for method in sorted({a for a, _, _ in grouped}):
        values = []
        for e in sorted({e for a, e, _ in grouped if a == method}):
            rr = [grouped.get((method, e, c), []) for c in study.COVER]
            if all(len(x) == study.METHOD[method]["reps"] for x in rr):
                values.append([np.mean([float(y[f]) for y in x]) for f in ("delta_common_gbit", "delta_full_gbit", "delta_full_minus_common_gbit") for x in rr])
        if not values:
            continue
        values = np.asarray(values).reshape(len(values), 3, len(study.COVER)).mean(axis=2)
        idx = rng.integers(0, len(values), size=(10000, len(values))) if confirmatory and len(values) == study.N else None
        for j, name in enumerate(("delta_common_gbit", "delta_full_gbit", "delta_full_minus_common_gbit")):
            lo, hi = np.quantile(values[idx, j].mean(1), [.025, .975]) if idx is not None else ("NA", "NA")
            summaries.append(dict(comparator=method, metric=name, n_roots=len(values), mean_gbit=float(values[:, j].mean()),
                                  ci_lo=float(lo) if idx is not None else lo, ci_hi=float(hi) if idx is not None else hi,
                                  inference="paired_root_bootstrap" if idx is not None else "descriptive_only"))
    return results, summaries, missing


def _timings(run_dir, rows, split, timing, *, selected_development=False):
    filename = {"evaluation": "decisions.csv.gz", "dev": "dev_decisions.csv.gz", "smoke": "smoke_decisions.csv.gz"}[split]
    if split == "dev" and selected_development:
        filename = "dev_selected_decisions.csv.gz"
    path = run_dir / filename
    if not path.exists() and path.with_suffix("").exists():
        path = path.with_suffix("")
    if not path.exists():
        return [], dict(status="NOT_RUN", reason="raw_per_decision_timing_missing")
    accepted = {_key(row) for row in rows}
    omitted = Counter()
    def stream():
        opener = gzip.open if path.suffix == ".gz" else open
        with opener(path, "rt", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if set(timing.HEAD) - set(reader.fieldnames or []):
                raise ValueError("Decision log misses required design columns")
            for row in reader:
                if _key(row) not in accepted:
                    omitted["calls_outside_successful_missions"] += 1
                    continue
                yield row
    try:
        groups = timing.validate_and_collect(rows, stream(), float(timing.study.SPEC["check_against_repository"]["slot_s"]))
        result = list(timing.summarize(groups))
        for method in {row["method"] for row in result}:
            p99 = [_number(row["p99_ms"]) for row in result if row["method"] == method and row["coverage"] != "pooled"]
            worst = max((x for x in p99 if x is not None), default=None)
            for row in result:
                if row["method"] == method:
                    row["worst_coverage_p99_ms"] = worst if worst is not None else "NA"
        return result, dict(status="CURRENTLY_VERIFIED_PASS", source=path.name, source_sha256=sha(path),
                            pooled_from_individual_calls=True, omitted=dict(omitted), timing_not_independent_performance_sample=True)
    except (OSError, ValueError, OverflowError) as exc:
        return [], dict(status="FAILED", source=path.name, reason=str(exc), omitted=dict(omitted))


def _metrics(rows):
    result = []
    for row in rows:
        energy, duration, clear, key = (float(row[x]) for x in ("energy_j", "duration_s", "clear_s", "key_gbit"))
        result.append(dict(row) | dict(experienced_blockage=1 - clear / duration if duration else "undefined_no_actions",
                           key_bit_per_j=key * 1e9 / energy if energy else "undefined_zero_energy",
                           key_bit_per_s=key * 1e9 / duration if duration else "undefined_no_actions",
                           clear_fraction=clear / duration if duration else "undefined_no_actions"))
    return result


def _verify_mission_rows(run_dir, rows, split="evaluation"):
    """Verify atomic provenance and re-evaluate every saved complete mission.

    This intentionally does real work: a complete CSV/hash match alone cannot
    authorize scientific inference. Native tolerances remain in native validate;
    deterministic scalar recomputations must exactly match the same-machine log.
    """
    from hap_uav_cvqkd.resources import config
    from hap_uav_cvqkd.qkd import terminal_key
    from hap_uav_cvqkd.simulation.mission import validate
    from hap_uav_cvqkd.energy import IEEE2019
    from hap_uav_cvqkd.planning.baselines import candidates
    from .runner import online_producer_identity
    cfg = config()
    expected_producer = digest(online_producer_identity())
    receipts = {}
    timing_buffers = {}
    for row in rows:
        path = trajectory_path(run_dir, row, split)
        folder = path.parent
        expected_folder = (run_dir / "missions" / split / str(row.get("cell_id", ""))).resolve()
        if not row.get("cell_id") or folder != expected_folder:
            raise ValueError("Mission trajectory path differs from its declared cell")
        receipt_path = folder / "receipt.json"
        receipt = read(receipt_path)
        if receipt.get("status") != "ok" or receipt.get("producer_id") != expected_producer:
            raise ValueError(f"{row['cell_id']}: missing successful current-producer receipt")
        registry = run_dir / "producer_registry" / (expected_producer + ".json")
        if not registry.is_file() or digest(read(registry)) != expected_producer:
            raise ValueError("Missing or corrupt producer registry")
        identity = read(folder / "identity.json")
        if receipt.get("identity") != identity or identity.get("split") != split:
            raise ValueError("Receipt/identity mismatch")
        saved_row = receipt.get("row", {})
        if not saved_row or _key(saved_row) != _key(row):
            raise ValueError("CSV/receipt cell mismatch")
        for field, value in saved_row.items():
            logged = row.get(field)
            if value is None:
                agrees = logged in (None, "")
            elif isinstance(value, (int, float)) and not isinstance(value, bool):
                agrees = _number(logged) == value
            else:
                agrees = str(logged) == str(value)
            if not agrees:
                raise ValueError(f"{row['cell_id']}: CSV/receipt mismatch in {field}")
        if any(v not in (None, "") for k, v in row.items() if k not in saved_row):
            raise ValueError("CSV has values not backed by its atomic receipt")
        if any(saved_row.get(k) != v for k, v in identity.items()):
            raise ValueError("Mission receipt row does not match its identity")
        artifacts = receipt.get("artifacts", {})
        if not {"trajectory.npz", "decisions.csv.gz", "identity.json"}.issubset(artifacts):
            raise ValueError("Mission receipt lacks required raw artifacts")
        for filename, checksum in artifacts.items():
            artifact = (folder / filename).resolve()
            if not artifact.is_relative_to(folder) or sha(artifact) != checksum:
                raise ValueError(f"{row['cell_id']}: raw artifact missing, changed or outside mission folder")
        with np.load(path, allow_pickle=False) as saved:
            arrays = {key: np.asarray(saved[key]) for key in saved.files}
        required = {"q", "actual", "energy", "remaining", "selected", "clear_total", "latency_ns"}
        if not required.issubset(arrays):
            raise ValueError("Missing native trajectory array")
        q = arrays["q"]
        if q.ndim != 2 or q.shape[1] != 2 or not len(q) or not np.isfinite(q).all():
            raise ValueError("Invalid native trajectory positions")
        slots = len(q) - 1
        if slots > 3000 or not np.array_equal(q[0], np.asarray(cfg.initial_xy)):
            raise ValueError("Invalid native horizon or initial position")
        for key in ("actual", "energy", "remaining", "clear_total"):
            if arrays[key].shape != (slots + 1,) or not np.isfinite(arrays[key]).all():
                raise ValueError(f"Invalid native {key} history")
        if arrays["selected"].shape != (slots,) or arrays["latency_ns"].shape != (slots,):
            raise ValueError("Action/timing array length does not match mission")
        if not np.isin(arrays["actual"], [0, 1]).all() or np.any(arrays["energy"] < 0) or np.any(arrays["latency_ns"] < 0):
            raise ValueError("Invalid blockage/energy/timing array")
        if arrays["energy"][0] != 0 or arrays["remaining"][0] != cfg.energy_j:
            raise ValueError("Initial energy accounting differs from native configuration")
        if not np.array_equal(arrays["remaining"][1:], arrays["remaining"][:-1] - arrays["energy"][1:]):
            raise ValueError("Remaining energy does not follow native per-slot subtraction")
        validate(arrays, cfg)
        if slots < 3000:
            heading = float(arrays["headings"][-1]) if "headings" in arrays else 0.0
            if any(candidates(q[-1], float(arrays["remaining"][-1]), heading, cfg, IEEE2019, dense=dense)["feasible"].any()
                   for dense in (False, True)):
                raise ValueError("Mission ended before the native horizon while a physical action remained feasible")
        clear_trace = np.r_[0.0, np.cumsum(arrays["actual"][1:] == 0) * cfg.dt_s]
        if not np.array_equal(clear_trace, arrays["clear_total"]):
            raise ValueError("Saved clear-time history differs from experienced blockage")
        expected = dict(duration_s=slots * cfg.dt_s, clear_s=float(clear_trace[-1]),
                        energy_j=float(arrays["energy"].sum()), violations=0,
                        key_gbit=float(terminal_key(q, arrays["actual"])[0]) / 1e9)
        for field, value in expected.items():
            if _number(row.get(field)) != value:
                raise ValueError(f"{row['cell_id']}: native recomputation mismatch in {field}")
        fallbacks = np.zeros(slots, np.uint8)
        calls = 0
        with gzip.open(folder / "decisions.csv.gz", "rt", encoding="utf-8-sig", newline="") as stream:
            _, design_timing = design_modules()
            reader = csv.DictReader(stream)
            if set(design_timing.HEAD) - set(reader.fieldnames or []):
                raise ValueError("Per-mission decision log lacks required timing fields")
            for decision in reader:
                if calls >= slots or int(decision["slot"]) != calls + 1 or _key(decision) != _key(row):
                    raise ValueError("Per-mission decision sequence differs from native trajectory")
                for field in ("protocol_id", "scenario_id", "rep_id"):
                    if str(decision[field]) != str(row[field]):
                        raise ValueError("Per-mission timing identity mismatch")
                if decision["mode"] != "fixed_work" or decision["fallback"] not in ("0", "1"):
                    raise ValueError("Invalid per-mission fixed-work timing regime")
                if int(decision["latency_ns"]) != arrays["latency_ns"][calls]:
                    raise ValueError("Per-mission raw timing differs from saved latency array")
                expected_decision = dict(action_id=int(arrays["selected"][calls]), actual_blockage=int(arrays["actual"][calls + 1]),
                                         q_x=float(q[calls + 1, 0]), q_y=float(q[calls + 1, 1]), energy_j=float(arrays["energy"][calls + 1]))
                for field, value in expected_decision.items():
                    if field in decision and _number(decision[field]) != value:
                        raise ValueError(f"Per-mission {field} differs from saved trajectory")
                fallbacks[calls] = int(decision["fallback"])
                calls += 1
        if calls != slots:
            raise ValueError("Per-mission raw decisions missing executed slots")
        timing_buffers[_key(row)] = (np.asarray(arrays["latency_ns"], np.int64), fallbacks, np.zeros(slots, bool), row)
        receipts[row["cell_id"]] = sha(receipt_path)
    aggregate = run_dir / ("decisions.csv.gz" if split == "evaluation" else split + "_decisions.csv.gz")
    if not aggregate.exists() and aggregate.with_suffix("").exists():
        aggregate = aggregate.with_suffix("")
    opener = gzip.open if aggregate.suffix == ".gz" else open
    with opener(aggregate, "rt", encoding="utf-8-sig", newline="") as stream:
        _, design_timing = design_modules()
        reader = csv.DictReader(stream)
        if set(design_timing.HEAD) - set(reader.fieldnames or []):
            raise ValueError("Aggregate decision log lacks required fields")
        for decision in reader:
            key = _key(decision)
            if key not in timing_buffers:
                raise ValueError("Aggregate timing contains an unknown mission")
            values, fallbacks, seen, row = timing_buffers[key]
            index = int(decision["slot"]) - 1
            if not 0 <= index < len(values) or seen[index]:
                raise ValueError("Aggregate timing contains a duplicate or invalid slot")
            if any(str(decision[f]) != str(row[f]) for f in ("protocol_id", "scenario_id", "rep_id")):
                raise ValueError("Aggregate timing identity differs from atomic receipts")
            if decision["mode"] != "fixed_work" or int(decision["latency_ns"]) != values[index] or decision["fallback"] != str(fallbacks[index]):
                raise ValueError("Aggregate timing differs from verified per-mission raw calls")
            seen[index] = True
    if any(not np.all(item[2]) for item in timing_buffers.values()):
        raise ValueError("Aggregate timing is missing executed decisions")
    return dict(status="CURRENTLY_VERIFIED_PASS", missions_verified=len(rows), native_full_metrics_recomputed=True,
                current_producer_id=expected_producer, receipt_sha256=receipts, aggregate_timing_sha256=sha(aggregate),
                aggregate_matches_raw_per_mission_calls=True)


def _verify_scientific_panel(run_dir, rows):
    from .lifecycle import verify_lock
    verify_lock(run_dir)
    with (run_dir / "plan.csv").open(encoding="utf-8-sig", newline="") as stream:
        planned = {_key(row): row for row in csv.DictReader(stream)}
    identity_fields = ("env_index", "coverage_pct", "method", "rep", "protocol_id", "weather_root", "scenario_id", "config_id", "rep_id")
    for row in rows:
        expected = planned.get(_key(row))
        if expected is None or any(str(row.get(f)) != str(expected.get(f)) for f in identity_fields):
            raise ValueError("Mission does not match the locked scenario/config/checkpoint schedule")
    result = _verify_mission_rows(run_dir, rows, "evaluation")
    result["locked_schedule_identity_verified"] = True
    return result


def _pareto(means, timings, study):
    macro = {x["method"]: x for x in means if x["coverage"] == "macro"}
    timing = {x["method"]: x for x in timings if x["coverage"] == "pooled" and _number(x["p99_ms"]) is not None}
    rows = []
    for method, mean in macro.items():
        if method not in timing:
            continue
        comparable = [a for a in macro if a in timing and macro[a].get("root_ids") == mean.get("root_ids")]
        yield_value, latency = float(mean["mean_gbit"]), float(timing[method]["p99_ms"])
        dominated = [a for a in comparable if float(macro[a]["mean_gbit"]) >= yield_value and float(timing[a]["p99_ms"]) <= latency
                     and (float(macro[a]["mean_gbit"]) > yield_value or float(timing[a]["p99_ms"]) < latency)]
        rows.append(dict(method=method, family=study.METHOD[method]["family"], mean_gbit=yield_value, p99_ms=latency,
                         n_roots=mean["n_roots"], root_ids=mean.get("root_ids", ""), frontier=not dominated,
                         dominated_by=";".join(dominated), comparable_methods=";".join(comparable),
                         interpretation="descriptive_sample_frontier"))
    return rows


def analyze(run_dir, profile="extended") -> dict[str, Any]:
    """Write auditable tables, inferring only from a full locked evaluation panel."""
    run_dir = Path(run_dir).resolve()
    study, timing = design_modules()
    if profile not in study.PROFILES:
        raise ValueError(f"Unknown profile: {profile}")
    out = run_dir / "analysis"
    out.mkdir(parents=True, exist_ok=True)
    candidates = [("evaluation", "missions.csv"), ("dev", "dev_selected_missions.csv"), ("dev", "dev_missions.csv"), ("smoke", "smoke_missions.csv")]
    split, source, rows = "none", None, []
    for selected_split, filename in candidates:
        path = run_dir / filename
        if path.exists():
            candidate = study.read_csv(path)
            if candidate:
                split, source, rows = selected_split, path, candidate
                break
    expected = sum(1 for _ in study.matrix(profile))
    report = dict(profile=profile, split=split, scope="NOT_RUN", expected_evaluation_missions=expected,
                  actual_rows=len(rows), confirmatory=False,
                  design_hashes={name: sha(ROOT / "design" / name) for name in ("study.py", "timing.py", "benchmark_protocol.json")},
                  limitations=["PE-limited finite-size key estimates are not a composable-security proof",
                               "Intervals condition on locked checkpoints/search streams; three fits provide limited training-variability evidence"])
    if source is None:
        report["reason"] = "No actual mission table exists"
        atomic_json(out / "status.json", report)
        return report
    report.update(source=source.name, source_sha256=sha(source), statuses=dict(Counter(x.get("status", "missing") for x in rows)))
    valid, excluded = _valid_rows(rows, study)
    report.update(successful_valid_rows=len(valid), excluded_rows=len(excluded))
    data, validation_error = None, None
    if split == "evaluation":
        try:
            data = study.complete_panel(profile, rows)
        except ValueError as exc:
            validation_error = str(exc)
    else:
        validation_error = "Development/smoke data cannot support confirmatory evaluation claims"
    lock = run_dir / "protocol.lock.json"
    if data is not None and not lock.exists():
        validation_error = "Complete structural panel exists but protocol.lock.json is absent"
    elif data is not None:
        locked = read(lock)
        report["protocol_lock_sha256"] = sha(lock)
        if locked.get("protocol_id") and {x["protocol_id"] for x in rows} != {locked["protocol_id"]}:
            validation_error = "Mission protocol_id differs from protocol lock"
    if profile != "extended":
        validation_error = "Only the complete prespecified extended panel supports confirmatory analysis in this project"
    integrity = dict(status="NOT_RUN", reason="A complete locked extended panel is required first")
    if data is not None and validation_error is None:
        try:
            integrity = _verify_scientific_panel(run_dir, rows)
            if integrity.get("status") != "CURRENTLY_VERIFIED_PASS" or integrity.get("missions_verified") != expected:
                raise ValueError("Scientific verifier did not verify every planned mission")
        except ImportError as exc:
            integrity = dict(status="BLOCKED_BY_ENVIRONMENT", reason=str(exc))
            validation_error = "Scientific integrity verification unavailable: " + str(exc)
        except (OSError, ValueError, KeyError, AssertionError, TypeError, RuntimeError) as exc:
            integrity = dict(status="FAILED", reason=str(exc))
            validation_error = "Scientific integrity verification failed: " + str(exc)
    atomic_json(out / "scientific_integrity.json", integrity)
    confirmatory = data is not None and validation_error is None
    report.update(confirmatory=confirmatory, scope="LOCKED_EVALUATION" if confirmatory else split.upper() + "_PARTIAL_DESCRIPTIVE",
                  panel_validation="CURRENTLY_VERIFIED_PASS" if data is not None else "INCOMPLETE_OR_INVALID",
                  panel_validation_reason=validation_error)
    report["scientific_integrity_status"] = integrity["status"]
    means, reps, roots = _descriptive(valid, study)
    paired, sensitivity, signs = [], [], []
    if confirmatory:
        means, paired, reps = study.estimate(profile, data)
        for row in means:
            row.update(inference="paired_root_percentile_bootstrap", root_ids=json.dumps(list(range(1, study.N + 1))))
        sensitivity, signs = _sensitivity(profile, data, study)
    _table(out / "means.csv", means, ["method", "coverage", "n_roots", "mean_gbit", "ci_lo", "ci_hi"])
    _table(out / "paired.csv", paired, ["reference", "comparator", "coverage", "delta_gbit", "ci_lo", "ci_hi", "p_raw", "p_holm"])
    _table(out / "replicates.csv", reps, ["method", "rep", "mean_gbit"])
    _table(out / "excluded_rows.csv", excluded, [*study.FIELDS, "analysis_exclusion"])
    _table(out / "root_differences.csv", _root_differences(roots), ["reference", "comparator", "env_index", "delta_gbit"])
    _table(out / "leave_one_checkpoint_out.csv", sensitivity, ["method", "omitted_rep", "mean_gbit"])
    _table(out / "sign_sensitivity.csv", signs, ["comparator", "p_sign_two_sided", "inference"])
    _table(out / "mission_metrics.csv", _metrics(valid), [*study.FIELDS, "experienced_blockage", "key_bit_per_j", "key_bit_per_s"])
    timing_rows, timing_status = _timings(run_dir, valid, split, timing,
                                         selected_development=source.name == "dev_selected_missions.csv")
    _table(out / "timing_summary.csv", timing_rows, ["method", "coverage", "calls", "mean_ms", "p99_ms"])
    atomic_json(out / "timing_status.json", timing_status)
    _table(out / "pareto.csv", _pareto(means, timing_rows, study), ["method", "mean_gbit", "p99_ms", "frontier"])
    try:
        common, common_summary, errors = _common_duration(run_dir, valid, split, confirmatory, study)
        common_status = dict(status="CURRENTLY_VERIFIED_PASS" if common and not errors else "PARTIAL" if common else "NOT_RUN",
                             actual_pairs=len(common), unavailable=errors, evaluator="hap_uav_cvqkd.qkd.terminal_key",
                             interpretation="full-minus-common includes finite-size re-estimation, not separable slot contribution")
    except ImportError as exc:
        common, common_summary = [], []
        common_status = dict(status="BLOCKED_BY_ENVIRONMENT", reason=str(exc))
    _table(out / "common_duration_pairs.csv", common, ["env_index", "coverage_pct", "comparator", "rep", "common_slots", "delta_common_gbit"])
    _table(out / "common_duration_summary.csv", common_summary, ["comparator", "metric", "n_roots", "mean_gbit", "ci_lo", "ci_hi"])
    atomic_json(out / "common_duration_status.json", common_status)
    report.update(timing_status=timing_status["status"], timing_source=timing_status.get("source"), common_duration_status=common_status["status"],
                  output_hashes={p.name: sha(p) for p in out.glob("*.csv")})
    atomic_json(out / "status.json", report)
    return report
