"""Closed-loop missions, exact native scoring and atomic per-mission resume."""
from __future__ import annotations
import copy
import csv
import gzip
import os
from pathlib import Path
import pickle
import time
import numpy as np

from hap_uav_cvqkd.resources import config as native_config
from .environment import Environment
from .io import atomic_json, canonical, csv_write, digest, sha, peak_rss_bytes


def online_producer_identity():
    """Bind resumed decisions to actual benchmark and native producer bytes."""
    import hap_uav_cvqkd
    from hap_uav_cvqkd.resources import RESOURCE_ROOT, verify_resources
    benchmark = Path(__file__).parent
    names = ("environment.py", "policies.py", "runner.py", "runtime.py", "neural.py",
             "training.py", "search.py", "ranknet.py", "scenario.py")
    native = Path(hap_uav_cvqkd.__file__).parent
    return dict(benchmark={name: sha(benchmark/name) for name in names},
                native_python={p.relative_to(native).as_posix():sha(p) for p in sorted(native.rglob("*.py"))},
                native_resources=verify_resources()["files"])


def atomic_pickle(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    with temp.open("wb") as f:
        pickle.dump(value, f, protocol=5)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, path)


def _number(value):
    if isinstance(value, np.generic):
        return value.item()
    return value


def run_mission(run_dir, split, identity, policy, tape, *, checkpoint_every=200, max_new_steps=None):
    """Resume own trusted checkpoint only; immutable identity binds weather and policy.

    A bounded call is an administrative pause, not a terminal mission. Policy
    latency includes candidate generation and final native feasibility checking.
    Environment stepping, actual future sampling and terminal scoring are outside.
    """
    run_dir = Path(run_dir)
    cell_id = identity.get("cell_id") or digest(identity)[:24]
    folder = run_dir / "missions" / split / cell_id
    folder.mkdir(parents=True, exist_ok=True)
    identity = dict(identity, cell_id=cell_id, split=split)
    producer = online_producer_identity()
    producer_id = digest(producer)
    atomic_json(run_dir / "producer_registry" / (producer_id + ".json"), producer, immutable=True)
    atomic_json(folder / "identity.json", identity, immutable=True)
    receipt_path = folder / "receipt.json"
    if receipt_path.exists():
        receipt = __import__("json").loads(receipt_path.read_text(encoding="utf-8"))
        if receipt["identity"] != identity or receipt.get("producer_id") != producer_id:
            raise ValueError("Existing mission identity mismatch")
        for filename, checksum in receipt["artifacts"].items():
            if sha(folder / filename) != checksum:
                raise ValueError("Stored mission artifact changed")
        return receipt
    environment = Environment(tape)
    checkpoint = folder / "checkpoint.pkl"
    decisions = []
    elapsed = 0.0
    if checkpoint.exists():
        # Files are created exclusively by this local experiment. Never load an
        # externally supplied pickle or a path outside this run directory.
        with checkpoint.open("rb") as f:
            state = pickle.load(f)
        if state["identity"] != identity or state.get("producer_id") != producer_id:
            raise ValueError("Paused mission identity mismatch")
        environment.load_state_dict(state["environment"])
        policy.load_state_dict(state["policy"])
        decisions = state["decisions"]
        elapsed = state["elapsed_s"]
    began = time.perf_counter()
    count = 0

    def save():
        atomic_pickle(checkpoint, dict(identity=identity, producer_id=producer_id, environment=environment.state_dict(),
                      policy=policy.state_dict(), decisions=decisions, elapsed_s=elapsed + time.perf_counter() - began))

    try:
        while not environment.done and (max_new_steps is None or count < max_new_steps):
            obs = environment.observation()
            start = time.perf_counter_ns()
            record = policy.act(obs)
            from .runtime import validate_record
            j = validate_record(obs, record)
            if j is not None:
                j = int(j)
                if not 0 <= j < len(record["q"]) or not record["feasible"][j]:
                    raise ValueError("Policy returned an invalid native action")
                q = np.asarray(record["q"][j])
                if np.any(q < 0) or np.any(q > obs.cfg.side_m):
                    raise ValueError("Invalid action geography")
            ns = time.perf_counter_ns() - start
            if j is not None:
                row = {key: identity[key] for key in ("env_index", "coverage_pct", "method", "rep", "protocol_id", "scenario_id", "rep_id")}
                row.update(slot=environment.slot + 1, latency_ns=ns, fallback=0, mode="fixed_work",
                           q_before_x=float(obs.q[0]), q_before_y=float(obs.q[1]), remaining_before_j=obs.remaining_j,
                           heading_before_rad=obs.heading_rad, past_clear_slots=obs.past_clear_slots,
                           action_id=j, q_x=float(q[0]), q_y=float(q[1]), energy_j=float(record["E"][j]),
                           candidate_count=len(record["q"]), feasible_count=int(record["feasible"].sum()),
                           dense=int(record.get("dense_search_used", record.get("dense_search", False))),
                           predicted_blockage=int(record["candidate_predicted_blockage"][j]),
                           internal_override=int(record.get("AI_override", False)), rank_margin=float(record.get("rank_margin", 0.0)))
                if "rank_scores" in record:
                    row["rank_scores_sha256"] = __import__("hashlib").sha256(np.ascontiguousarray(record["rank_scores"]).tobytes()).hexdigest()
                if "search_metadata" in record:
                    row["search_metadata"] = canonical(record["search_metadata"]).decode("utf-8")
            _, _, done, info = environment.step(record, j)
            if j is not None:
                row["actual_blockage"] = info["actual_blocked"]
                decisions.append(row)
            count += 1
            if count % checkpoint_every == 0:
                save()
    except BaseException:
        save()
        raise
    save()
    if not environment.done:
        return dict(status="partial", identity=identity, completed_slots=environment.slot, checkpoint=str(checkpoint))
    arrays = environment.arrays()
    K = len(arrays["q"]) - 1
    arrays["clear_total"] = np.r_[0.0, np.cumsum(arrays["actual"][1:] == 0) * environment.cfg.dt_s]
    for key in ("latency_ns", "candidate_count", "feasible_count", "dense"):
        arrays[key] = np.asarray([r[key] for r in decisions], dtype=np.int64)
    temp = folder / "trajectory.tmp.npz"
    np.savez_compressed(temp, **arrays)
    os.replace(temp, folder / "trajectory.npz")
    if decisions:
        with gzip.open(folder / "decisions.csv.gz", "wt", encoding="utf-8", newline="") as f:
            fields = list(dict.fromkeys(k for row in decisions for k in row))
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(decisions)
    else:
        with gzip.open(folder / "decisions.csv.gz", "wt", encoding="utf-8") as f:
            f.write("env_index,coverage_pct,method,rep,protocol_id,scenario_id,rep_id,slot,latency_ns,fallback,mode\n")
    final = environment._finish_info()
    clear = float(arrays["clear_total"][-1])
    duration = K * environment.cfg.dt_s
    blocked_ratio = float(np.mean(arrays["actual"][1:] == 1)) if K else None
    if K and abs(clear - duration * (1 - blocked_ratio)) > 1e-9:
        raise ValueError("Per-mission cloud accounting inconsistent")
    key_gbit = final.get("key_gbit", final.get("terminal_key_gbit"))
    if key_gbit is None:
        raise ValueError("Native final key result missing")
    result = dict(identity, status="ok", key_gbit=float(key_gbit), energy_j=float(arrays["energy"].sum()),
                  duration_s=duration, clear_s=clear, violations=0, blockage_ratio=blocked_ratio,
                  key_per_joule_bits=float(key_gbit)*1e9/float(arrays["energy"].sum()) if K else None,
                  key_per_second_bits=float(key_gbit)*1e9/duration if K else None,
                  termination_reason=environment.termination_reason, elapsed_s=elapsed + time.perf_counter() - began,
                  peak_rss_bytes=peak_rss_bytes(), trajectory_path=str((folder / "trajectory.npz").relative_to(run_dir)))
    artifacts = {name: sha(folder / name) for name in ("trajectory.npz", "decisions.csv.gz", "identity.json")}
    receipt = dict(status="ok", identity=identity, producer_id=producer_id, row=result, artifacts=artifacts,
                   scientific_label="PE-limited finite-size estimate", composable_security_ready=False)
    atomic_json(receipt_path, receipt, immutable=True)
    return receipt


def export_split(run_dir, split):
    """Rebuild tables exclusively from successful verified atomic receipts."""
    from .io import read
    run_dir = Path(run_dir)
    receipts = []
    for p in sorted((run_dir / "missions" / split).glob("*/receipt.json")):
        receipt = read(p)
        if receipt.get("status") != "ok" or receipt["identity"] != read(p.parent / "identity.json"):
            raise ValueError("Invalid mission receipt or identity")
        for filename, checksum in receipt["artifacts"].items():
            artifact = (p.parent / filename).resolve()
            if not artifact.is_relative_to(p.parent.resolve()) or sha(artifact) != checksum:
                raise ValueError("Stored mission artifact changed before export")
        if any(receipt["row"].get(k) != v for k, v in receipt["identity"].items()):
            raise ValueError("Export row identity mismatch")
        receipts.append(receipt)
    if not receipts:
        return 0
    rows = [r["row"] for r in receipts]
    prefix = "" if split == "evaluation" else split + "_"
    csv_write(run_dir / (prefix + "missions.csv"), rows)
    temp = run_dir / (prefix + "decisions.tmp.csv.gz")
    with gzip.open(temp, "wt", encoding="utf-8", newline="") as target:
        writer = None
        for receipt in receipts:
            path = run_dir / "missions" / split / receipt["identity"]["cell_id"] / "decisions.csv.gz"
            with gzip.open(path, "rt", encoding="utf-8", newline="") as source:
                reader = csv.DictReader(source)
                if writer is None:
                    fields = ["env_index", "coverage_pct", "method", "rep", "protocol_id", "scenario_id", "rep_id", "slot", "latency_ns", "fallback", "mode"]
                    writer = csv.DictWriter(target, fieldnames=fields, extrasaction="ignore")
                    writer.writeheader()
                for row in reader:
                    writer.writerow(row)
    os.replace(temp, run_dir / (prefix + "decisions.csv.gz"))
    return len(rows)
