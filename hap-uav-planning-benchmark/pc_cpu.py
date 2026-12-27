"""Relocate the independent CPU panel without changing committed identities."""
from collections import Counter
import pickle
import subprocess
import sys

from pc_common import ROOT, CPU, Path, data, require, sha
from cpu_benchmark import confirmation, controller, missions, preflight, storage
from hap_benchmark.io import digest
from hap_benchmark.scenario import load_tape
from hap_benchmark.environment import Environment

OUT = ROOT / CPU
native_identity = missions.identity
native_accepted = missions.accepted


def local_tape(name):
    path = Path(name)
    require(path.parents[2].name == "weather" and path.parents[1].name in ("pilot", "evaluation"),
            "unexpected tape locator")
    mapped = OUT / Path(*path.parts[-4:])
    require(mapped.resolve().is_relative_to(OUT / "weather"), "unsafe local tape")
    return mapped


def identity(role, row, plan):
    # Native identity checks the local tape hash, coverage, root and protocol.
    ident = native_identity(role, row, plan)
    saved = OUT / "missions" / role / row["cell_id"] / "identity.json"
    if saved.is_file():
        old = data(saved)
        require(local_tape(old["tape_path"]) == Path(ident["tape_path"]), "weather root moved")
        require(dict(old, tape_path=ident["tape_path"]) == ident, "CPU identity mismatch")
        return old
    return ident


def accepted(role, ident, plan):
    row = native_accepted(role, ident, plan)
    if row is not None:
        # Only downstream I/O gets the local path. Receipts stay byte-identical.
        row["tape_path"] = str(local_tape(ident["tape_path"]))
    return row


def verify_panel(verify_states=False):
    from hap_benchmark.runner import online_producer_identity
    from cpu_benchmark.planners import make
    audit, registry = preflight.evidence()
    pilot = data(OUT / "pilot_design.json")
    lock = data(OUT / "protocol.lock.json")
    require(preflight.OUT == OUT and data(OUT / "preflight.json") == audit
            and registry == data(OUT / "seed_manifest.json")
            and audit["native_producer_id"] == digest(online_producer_identity())
            and pilot == missions.design(audit, registry)
            and lock["phase"] == "FROZEN_CPU_ONLY" and lock["pilot_design"] == digest(pilot)
            and lock["schedule"] == missions.schedule("evaluation", registry)
            and lock["producers"] == missions.producers()
            and lock["worker_pilot"] == sha(OUT / "worker_pilot.json")
            and lock["smoke"] == sha(OUT / "test_smoke.log"), "CPU protocol or dependency changed")
    for name, h in lock["reporting_sources"].items():
        require(sha(ROOT / "cpu_benchmark" / name) == h, name)
    for entry in lock["pilot_receipts"]:
        require(sha(OUT / "missions/pilot" / entry["cell_id"] / "receipt.json") == entry["receipt_sha256"],
                "pilot receipt mismatch")
    manifest = data(ROOT / "experiment_manifest.json")["cpu"]
    saved = {r["id"]: r for r in manifest}
    require(len(saved) == len(manifest) == 410, "duplicate CPU ID")
    counts = Counter()
    for role, plan in (("pilot", pilot), ("evaluation", lock)):
        for cell in plan["schedule"]:
            key = role + "/" + cell["cell_id"]
            item = saved[key]
            directory = OUT / "missions" / key
            ident = identity(role, cell, plan)
            done = accepted(role, ident, plan)
            ckpt = directory / "checkpoint.pkl"
            if item["status"] == "Completed":
                require(done and done["receipt_sha256"] == item["receipt_sha256"], "missing receipt " + key)
            if done:
                counts[role + "_completed"] += 1
            elif ckpt.exists():
                counts["resume"] += 1
            else:
                # A fresh worker writes identity.json before its first atomic
                # checkpoint. Its identity has already passed the check above.
                require(item["status"] == "Not started" and not (directory / "trajectory.npz").exists()
                        and not (directory / "decisions.csv.gz").exists(), "missing checkpoint " + key)
                counts["pending"] += 1
            if ckpt.exists() and (verify_states or not done):
                state = pickle.loads(ckpt.read_bytes())
                require(state["identity"] == ident and state["producer_id"] == plan["native_producer_id"]
                        and len(state["decisions"]) >= item.get("slots", 0), "mission checkpoint " + key)
                env = Environment(load_tape(local_tape(ident["tape_path"])))
                env.load_state_dict(state["environment"])
                policy = make(cell["method"], cell["rng_seed"], audit["stats"])
                policy.load_state_dict(state["policy"])
                require(env.slot == len(state["decisions"]), "checkpoint slot mismatch")
    require(counts["pilot_completed"] == 10, "pilot incomplete")
    print("CPU skip/resume plan", dict(counts))
    return counts


class WorkerProcess:
    CREATE_NO_WINDOW = subprocess.CREATE_NO_WINDOW

    @staticmethod
    def Popen(command, **options):
        require(command[4:6] == ["-m", "cpu_benchmark.storage"], "unexpected child")
        return subprocess.Popen(command[:4] + [str(ROOT / "pc_cpu.py")] + command[6:], **options)


def relocate():
    for module in (controller, confirmation, missions):
        module.identity, module.accepted = identity, accepted
    missions.load_tape = lambda path: load_tape(local_tape(path))
    controller.subprocess = WorkerProcess


def run():
    relocate()
    controller.run()


if __name__ == "__main__":
    # Entry for the native supervisor's individual subprocesses.
    from pc_common import check_pins
    check_pins(ROOT)
    relocate()
    storage.enable()
    missions.worker(*sys.argv[1:])
