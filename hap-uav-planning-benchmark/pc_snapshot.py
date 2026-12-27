"""Read-only export of the original paused extended run and locked CPU panel.

Use the original benchmark venv. The destination must be a fresh private folder.
Only load trusted local artifacts from the two study directories.
"""
import argparse
from collections import Counter
from datetime import datetime
from itertools import product
import json
import pickle
import sys
import time
import zipfile

from pc_common import (ARCHIVE, CPU, PILOT, PINS, RANKNET, ROOT, RUN, WHEEL, Path,
                       checksum, data, dump, require, sha)


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def inventory(folder):
    return {p: (s.st_size, s.st_mtime_ns, s.st_ino)
            for p in folder.rglob("*") if p.is_file() and p.name in (
                "identity.json", "receipt.json", "checkpoint.pkl", "trajectory.npz", "decisions.csv.gz")
            for s in (p.stat(),)}


def cut(base):
    from cpu_benchmark.monitor import shared_read
    # No handle may block a worker's atomic rename. Require a common stable
    # interval across both inventories and the controller counters.
    for _ in range(40):
        try:
            before = inventory(base / "missions")
            live = shared_read(base / "progress.json")
            files = {p: shared_read(p) for p in before}
            stamp = now()
            if before == inventory(base / "missions") and shared_read(base / "progress.json") == live:
                status = json.loads(live)
                receipts = [p for p in files if p.name == "receipt.json" and p.parent.parent.name == "evaluation"]
                partial = {p.parent.name for p in files if p.name == "checkpoint.pkl"
                           and p.with_name("receipt.json") not in files}
                active = {r["cell_id"] for r in status.get("active", [])}
                if (len(receipts) == status["completed"] and partial == active
                        and all(p.with_name("checkpoint.pkl") in files for p in files)
                        and all(p.with_name("receipt.json") in files for p in files
                                if p.name in ("trajectory.npz", "decisions.csv.gz"))):
                    files[base / "progress.json"] = live
                    return files, stamp, status
        except (PermissionError, FileNotFoundError):
            pass
        time.sleep(1)
    raise RuntimeError("No coherent CPU receipt/checkpoint boundary. Retry to a fresh directory.")


def jobs(protocol, active):
    from hap_benchmark.io import derive_seed
    from hap_benchmark.pipeline import TRAINED, METHODS
    rl = protocol["rl"]
    require(protocol["profiles"]["extended"] == list(METHODS), "profile")
    rows = []
    for method in TRAINED:
        for lr, reward in product(rl["tuning_lr"], rl["tuning_rewards"]):
            rows.append(dict(id=f"{method}/pilot/lr{lr:g}_{reward}", method=method,
                             lr=lr, reward=reward, target=rl["pilot_interactions_per_config"],
                             seed=derive_seed("training", method, "pilot") % 2**32))
        for rep in range(1, rl["final_training_seeds"] + 1):
            rows.append(dict(id=f"{method}/final/rep{rep}", method=method,
                             target=rl["final_interactions_per_training_seed"],
                             seed=derive_seed("training", method, rep) % 2**32,
                             selection="development winner pending"))
    require(sum(x["target"] for x in rows) == 17_000_000, "RL budget mismatch")
    for rep in range(1, 4):
        rows.append(dict(id=f"ranknet/rep{rep}", method="ranknet", max_epochs=rl["ranknet"]["max_epochs"],
                         seed=derive_seed("ranknet-init", rep) % 2**32))
    require(len(set(x["id"] for x in rows)) == len(rows) == 38, "experiment ID")
    for row in rows:
        row["status"] = "Not started"
        if row["id"] == PILOT.relative_to(RUN / "training").as_posix():
            require(row["seed"] == active["training_seed"], "seed mismatch")
            row.update(status="PAUSED", steps=active["steps"])
    reps = {r["id"]: r["reps"] for r in protocol["methods"]}
    count = sum(reps[m] for m in METHODS) * protocol["scenario"]["evaluation_seed_count"] * len(
        protocol["scenario"]["target_coverage_pct"])
    require(count == 2160, "extended schedule mismatch")
    return dict(training=rows, extended_evaluation=dict(count=count, status="NOT_RUN", ids="assigned only at freeze"),
                seed_manifest=(RUN / "seed_manifest.json").as_posix(), profile="extended")


def export(args):
    src, release, out = args.benchmark.resolve(), args.release.resolve(), args.out.resolve()
    require(not out.is_relative_to(src) and not out.is_relative_to(release), "separate destination required")
    sys.path[:0] = [str(src), str(src / "src")]
    from cpu_benchmark import preflight, missions
    from cpu_benchmark.monitor import shared_read
    from hap_benchmark import training
    from hap_benchmark.io import digest
    import torch

    base, run = src / CPU, src / RUN
    require(preflight.OUT == base and preflight.DEFAULT_RELEASE.resolve() == release, "wrong study")
    require(not (run / "protocol.lock.json").exists() and not (run / "artifact_manifest.json").exists(),
            "only the pre-freeze extended handoff is supported")
    for rel, expected in PINS.items():
        path = release / rel.name if rel.name == "RELEASE_MANIFEST.json" else src / rel
        require(sha(path) == expected, rel)
    audit, registry = preflight.evidence()
    plan, lock = data(base / "pilot_design.json"), data(base / "protocol.lock.json")
    require(audit == data(base / "preflight.json") and registry == data(base / "seed_manifest.json")
            and plan == missions.design(audit, registry) and lock["phase"] == "FROZEN_CPU_ONLY"
            and lock["pilot_design"] == digest(plan) and lock["manifest"] == digest(registry)
            and lock["schedule"] == missions.schedule("evaluation", registry)
            and lock["producers"] == missions.producers() and len(lock["pilot_receipts"]) == 10,
            "independent CPU lock")
    for row in lock["pilot_receipts"]:
        require(sha(base / "missions/pilot" / row["cell_id"] / "receipt.json") == row["receipt_sha256"],
                "pilot evidence")
    require(all(sha(src / "cpu_benchmark" / name) == h for name, h in lock["reporting_sources"].items()),
            "CPU reporting producer")
    prog = data(src / PILOT / "progress.json")
    require(prog["status"] == "PAUSED" and prog["steps"] == 79488 and
            prog["checkpoint"] == data(src / PILOT / "checkpoint.json") and
            prog["checkpoint"]["sha256"] == "f3fb97fd4ce4650dc092a90ebfcf3d763d8fc2fb20f2d5ca028b482c41410fac",
            "source changed since handoff review")
    require([p.parent for p in (run / "training").rglob("resolved.json")] == [src / PILOT], "new training detected")
    experiments = jobs(data(run / "resolved_protocol.json"), prog)
    out.mkdir(parents=True, exist_ok=False)
    files, checkpoints = {}, []
    archive = out / ARCHIVE
    with zipfile.ZipFile(archive.with_suffix(".partial"), "x", compression=zipfile.ZIP_DEFLATED, compresslevel=2) as z:
        def put(rel, blob, expected=None):
            key = Path(rel).as_posix()
            h = checksum(blob)
            require(key not in files and (expected is None or expected == h), "invalid input " + key)
            files[key] = h
            z.writestr(key, blob, compress_type=zipfile.ZIP_STORED if key.endswith(".whl") else zipfile.ZIP_DEFLATED)
            if key.endswith(("/checkpoint.pkl", ".pt")):
                record = dict(path=key, sha256=h, bytes=len(blob))
                if key.endswith(".pkl"):
                    state = pickle.loads(blob)
                    require(state["producer_id"] == audit["native_producer_id"]
                            and state["identity"]["cell_id"] == Path(key).parent.name, "mission state")
                    record.update(kind="mission", slots=len(state["decisions"]))
                elif key.endswith("/model.pt"):
                    record.update(kind="deployment")
                else:
                    import io
                    state = torch.load(io.BytesIO(blob), map_location="cpu", weights_only=False)
                    parent = src / Path(key).parent
                    ptr = data(parent / "checkpoint.json")
                    require(state["schema"] == training.SCHEMA and state["producer"] == training.producer_identity()
                            and state["identity_hash"] == ptr["identity_hash"]
                            and state["steps"] <= ptr["steps"], "uncommitted training slot")
                    current = ptr["file"] == Path(key).name
                    if current:
                        require(h == ptr["sha256"] and ptr["steps"] == state["steps"], "checkpoint pointer")
                    record.update(kind="learner", current=current, steps=state["steps"], method=state["config"]["method"],
                                  updates=state["updates"], episodes=state["completed_episodes"],
                                  state=sorted(state), learner=sorted(state["learner"]), rng=sorted(state["rng"]))
                checkpoints.append(record)

        for rel in (RANKNET, WHEEL, Path("docs/verification/weather_calibration.json")):
            put(rel, (src / rel).read_bytes(), PINS.get(rel))
        for rel, h in data(release / "RELEASE_MANIFEST.json")["files"].items():
            put(Path("vendor/release") / rel, (release / rel).read_bytes(), h)
        put("vendor/release/RELEASE_MANIFEST.json", (release / "RELEASE_MANIFEST.json").read_bytes())
        if args.packages:
            for whl in sorted(args.packages.glob("*.whl")):
                put(Path("vendor/packages") / whl.name, whl.read_bytes())
        allowed = {r["weather_root"] for role in ("train", "smoke", "dev")
                   for r in data(run / "seed_manifest.json")["roles"][role]}
        for folder in ("audit", "controller", "training", "verification", "smoke_training",
                       "missions/train_statistics", "weather"):
            for p in sorted((run / folder).rglob("*")):
                if not p.is_file() or p.suffix in (".tmp", ".partial", ".guard", ".lock", ".pyc"):
                    continue
                if folder == "weather":
                    require(p.parent.name in allowed, "outside non-evaluation cache")
                put(p.relative_to(src), p.read_bytes())
        for p in run.iterdir():
            if p.is_file() and p.suffix in (".json", ".csv", ".gz", ".md", ".tex"):
                put(p.relative_to(src), p.read_bytes())
        for p in base.iterdir():
            if p.is_file() and (p.suffix in (".json", ".md", ".csv", ".txt") or p.name in
                                ("test_smoke.log", "verification.log", "guard.log")) and p.name != "progress.json":
                put(p.relative_to(src), shared_read(p))
        for folder in ("weather", "validation", "failures", "logs", "recovery"):
            for p in sorted((base / folder).rglob("*")):
                if p.is_file() and p.suffix in (".npy", ".json", ".log"):
                    put(p.relative_to(src), shared_read(p))
        for p in ("followup_queue.json", "followup_archive.json", "followup_schedule.json",
                  "followups/control/last_check.json", "followups/STAGE2_REQUEST.md", "CONTINUATION.md",
                  "RUNNING_STATUS.md", "design/benchmark_protocol.json"):
            put(Path("private/history") / p, (src / p).read_bytes())
        captured, stamp, status = cut(base)
        cpu_rows = []
        for role, protocol in (("pilot", plan), ("evaluation", lock)):
            for row in protocol["schedule"]:
                folder = base / "missions" / role / row["cell_id"]
                receipt = captured.get(folder / "receipt.json")
                ckpt = captured.get(folder / "checkpoint.pkl")
                item = dict(id=role + "/" + row["cell_id"], method=row["method"], status="Not started")
                if ckpt:
                    state = pickle.loads(ckpt)
                    ident = missions.identity(role, row, protocol)
                    require(state["identity"] == ident == json.loads(captured[folder / "identity.json"]), "identity")
                    item.update(status="checkpoint", slots=len(state["decisions"]))
                if receipt:
                    r = json.loads(receipt)
                    require(ckpt and r["identity"] == ident and r["status"] == "ok" and
                            all(checksum(captured[folder / k]) == h for k, h in r["artifacts"].items()), item)
                    item.update(status="Completed", receipt_sha256=checksum(receipt))
                cpu_rows.append(item)
        require(len({r["id"] for r in cpu_rows}) == len(cpu_rows) == 410, "CPU duplicate IDs")
        experiments["cpu"] = cpu_rows
        experiments["train_statistics_completed"] = [r["cell_id"] for r in data(run / "train_statistics.json")["rows"]]
        for p, blob in captured.items():
            put(p.relative_to(src), blob)
        require(data(src / PILOT / "progress.json") == prog and not (run / "protocol.lock.json").exists(),
                "training advanced during copy")
        meta = dict(captured=stamp, a2c=prog, cpu=status, stage2=data(src / "followups/control/last_check.json"),
                    extended_lock=False, stage4="NOT_RUN", checkpoint_counts=dict(Counter(x["kind"] for x in checkpoints)))
        for name, value in (("training_status.json", meta), ("experiment_manifest.json", experiments),
                            ("checkpoint_manifest.json", dict(captured=stamp, files=checkpoints))):
            put(name, dump(value))
            (out / name).write_bytes(dump(value))
        z.writestr("SHA256SUMS.txt", "".join(f"{h}  {p}\n" for p, h in sorted(files.items())))
    archive.with_suffix(".partial").rename(archive)
    for name in ("restore_snapshot.ps1", "RESTORE_INSTRUCTIONS.md"):
        (out / name).write_bytes((ROOT / name).read_bytes())
    with zipfile.ZipFile(archive) as z:
        for key, h in files.items():
            require(checksum(z.read(key)) == h, key)
    sums = "".join(f"{sha(p)}  {p.name}\n" for p in sorted(out.iterdir()) if p.is_file())
    (out / "SHA256SUMS.txt").write_bytes(sums.encode())
    print(stamp, len(files), len(checkpoints), meta["checkpoint_counts"], status["completed"], archive.stat().st_size)
    print(sums)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("benchmark", "release", "out", "packages"):
        parser.add_argument("--" + flag, type=Path, required=flag != "packages")
    export(parser.parse_args())
