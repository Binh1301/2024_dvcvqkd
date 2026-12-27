"""Non-training migration checks. All fit diagnostics use disposable copies."""
import argparse
from collections import Counter
import hashlib
import importlib
from importlib.metadata import version
import pkgutil
import platform
import shutil
import tempfile

from pc_common import ROOT, RUN, PILOT, Path, check_pins, data, require, sha, dump
from pc_restore import verify_files, hashes, read


def environment(request):
    require(platform.python_version() == "3.12.10" and platform.machine().lower() in ("amd64", "x86_64"),
            "locked preflight requires CPython 3.12.10 x64")
    check_pins(ROOT)
    for line in read(ROOT / "requirements-lock.txt").splitlines():
        name, expected = line.split("==")
        require(version(name).split("+")[0] == expected, name)
    import hap_benchmark
    import cpu_benchmark
    import torch
    from pc_device import resolve
    from hap_benchmark import audit, io
    require(ROOT == io.ROOT, "wrong editable install")
    for package in (hap_benchmark, cpu_benchmark):
        for entry in pkgutil.iter_modules(package.__path__, package.__name__ + "."):
            importlib.import_module(entry.name)
    release = audit.verify_release(expected_entries=190)
    installed = audit.installed_identity()
    require(audit.FROZEN_SHA256 in installed["files"].values(), "frozen V1")
    device = resolve(request)
    print("Python", platform.python_version(), "torch", torch.__version__, "CUDA", torch.version.cuda,
          "GPU", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "unavailable", "training", device)
    print("Release", release["snapshot_sha256"], "installed package files", installed["verified_files"])
    return device


def verify_extended(full=False):
    from hap_benchmark import audit, lifecycle, pipeline, training
    from pc_snapshot import jobs
    from pc_device import ranknet_done
    run = ROOT / RUN
    spec = data(run / "resolved_protocol.json")
    meta = data(ROOT / "training_status.json")
    exp = data(ROOT / "experiment_manifest.json")
    matrix = jobs(spec, meta["a2c"])
    require(all(exp[k] == v for k, v in matrix.items()), "extended manifest")
    require(spec["selected_profile"] == "extended" and spec["original_stage4"] == spec["original_heldout"] == "NOT_RUN",
            "protected splits")
    require(data(run / "smoke_complete.json")["status"] == lifecycle.PASS, "smoke receipt")
    require(data(run / "weather_verification.json") == data(ROOT / "docs/verification/weather_calibration.json"),
            "weather calibration")
    for kind in ("lightweight", "full_regression"):
        lifecycle._native_audit(run, kind, audit.verify_release(expected_entries=190), {})
    audit.validate_seed_registry(run)
    stats = data(run / "train_statistics.json")
    require([r["cell_id"] for r in stats["rows"]] == exp["train_statistics_completed"] and len(stats["rows"]) == 16,
            "calibration missions")
    if (run / "protocol.lock.json").exists():
        lifecycle.verify_lock(run)
    pool = pipeline.ScenarioPool(run)
    tally = Counter()
    for job in matrix["training"]:
        folder = run / "training" / job["id"]
        if job["method"] == "ranknet":
            if (folder / "checkpoint.pt").exists():
                complete = ranknet_done(folder, job["seed"])
                tally["completed" if complete else "resume"] += 1
            else:
                require(not (folder / "receipt.json").exists() and not (folder / "training_log.json").exists(),
                        "RankNet checkpoint missing")
                tally["pending"] += 1
            continue
        if not (folder / "checkpoint.json").exists():
            require(job["status"] == "Not started" and not any(folder.glob("checkpoint-*.pt"))
                    and not any((folder / n).exists() for n in ("progress.json", "model.pt", "training_log.jsonl")),
                    "missing committed pointer " + job["id"])
            tally["pending"] += 1
            continue
        state = training.load_training_checkpoint(folder)
        cfg = state["config"]
        identity = data(folder / "resolved.json")
        h = hashlib.sha256(training._json(identity).encode()).hexdigest()
        require(identity == dict(config=cfg, producer=training.producer_identity(), scenario_manifest=pool.manifest_hash)
                and state["identity_hash"] == h == data(folder / "checkpoint.json")["identity_hash"]
                and state["producer"] == identity["producer"] and state["scenario_manifest"] == pool.manifest_hash
                and cfg["seed"] == job["seed"] and cfg["target_steps"] == job["target"]
                and cfg["method"] == job["method"] and job.get("steps", 0) <= state["steps"] <= job["target"]
                and (folder / "training_log.jsonl").stat().st_size >= state["log_offset"], job["id"])
        if "reward" in job:
            require((cfg["lr"], cfg["reward"]) == (job["lr"], job["reward"]), "pilot config")
        done = state["status"] == "COMPLETE_BUDGET_LIMITED" and (folder / "progress.json").exists() and (
            data(folder / "progress.json").get("model_sha256") is not None)
        if done:
            require(state["steps"] == job["target"], "incomplete budget")
            training.load_for_inference(folder)
        tally["completed" if done else "resume"] += 1
        print(job["id"], state["steps"], "/", job["target"], state["status"])
    require(sum(tally.values()) == 38, "job count")
    if full:
        import torch
        inventory = data(ROOT / "checkpoint_manifest.json")["files"]
        for item in inventory:
            file = ROOT / item["path"]
            require(file.stat().st_size == item["bytes"] and sha(file) == item["sha256"], item["path"])
            if item["kind"] == "learner":
                state = torch.load(file, map_location="cpu", weights_only=False)
                require(state["steps"] == item["steps"] and state["producer"] == training.producer_identity()
                        and sorted(state) == item["state"] and sorted(state["rng"]) == item["rng"], file)
            if item["kind"] == "deployment":
                training.load_for_inference(file)
        print("Checkpoint inventory", dict(Counter(r["kind"] for r in inventory)))
    print("Extended skip/resume plan", dict(tally))
    return tally


def smoke(device, reference=False):
    from hap_benchmark import training, pipeline, environment, neural, scenario
    from pc_device import training_device
    from hap_benchmark.io import derive_seed
    import torch
    run = ROOT / RUN
    pool = pipeline.ScenarioPool(run)
    pool.streams = 4

    def cached(index):
        entry = pool.entries[index]
        folder = run / "weather" / entry["weather_root"]
        require((folder / "scenario.json").is_file(), "smoke may only use stored training weather")
        return scenario.build(entry["weather_seed"], folder), folder

    pool.root = cached  # No heartbeat, new root generation or production writes.
    current = training.load_training_checkpoint(ROOT / PILOT)
    cfg = current["config"]
    require(cfg["scenario_manifest_hash"] == pool.manifest_hash, "scenario mapping")
    torch.set_num_threads(1)
    with tempfile.TemporaryDirectory() as tmp, training_device(device):
        work = Path(tmp) / "copy"
        shutil.copytree(ROOT / PILOT, work)
        first = pool(current["episodes"][0], 0)
        env = environment.Environment(first["tape"], reward=cfg["reward"], alpha=cfg["alpha"])
        env.load_state_dict(current["envs"][0])
        sample = neural.sample_from_batch(environment.candidate_batch(env.observation()))
        learner = training.Learner("a2c", len(sample.state), cfg["seed"], cfg["lr"])
        learner.load_state_dict(current["learner"])
        picked = learner.act(sample)[0]
        require(sample.mask[picked], "inference not feasible")
        require(next(learner.net.parameters()).device.type == device, "wrong network device")
        print("A2C restored, feasible action", picked)
        if reference:
            require(device == "cpu" and current["steps"] == 79488, "reference is for the initial CPU copy")
            p = data(work / "checkpoint.json")
            old = work / "checkpoint-1.pt"
            require(sha(old) == "f8e41d0c20503174b54bf7d34b1edfb3c09acac13e22492e819823f111b09b63", old)
            (work / "checkpoint.json").write_bytes(dump(dict(p, file=old.name, sha256=sha(old), steps=79000)))
            training.run_training(cfg, work, pool, max_new_steps=488)
            replay = training.load_training_checkpoint(work)
            from test_resume import ResumeTests
            for key in ("learner", "rng", "episodes", "steps", "envs", "scenario_ids", "nstep",
                        "rollouts", "replay", "updates", "completed_episodes", "last_loss"):
                ResumeTests().assert_nested_equal(current[key], replay[key])
            require((work / "training_log.jsonl").read_bytes() == (ROOT / PILOT / "training_log.jsonl").read_bytes(),
                    "CPU training log mismatch")
            print("CPU 79000 -> 79488 reference matched including RNG, optimizer, environments and log")
        receipt = training.run_training(cfg, work, pool, max_new_steps=4)
        require(receipt["steps"] == current["steps"] + 4, "resume delta")
        print("Temporary A2C checkpoint", receipt["steps"])
        from test_resume import tiny_config, diagnostic_provider
        for method in pipeline.TRAINED:
            directory = Path(tmp) / method
            tiny = tiny_config(method)
            training.run_training(tiny, directory, diagnostic_provider, max_new_steps=5)
            result = training.run_training(tiny, directory, diagnostic_provider)
            ptr = sha(directory / "checkpoint.json")
            require(training.run_training(tiny, directory, diagnostic_provider) == result
                    and sha(directory / "checkpoint.json") == ptr and result["updates"] > 0, method)
        print("Five disposable learners updated, resumed and skipped when complete")
        from hap_benchmark import ranknet
        directory = Path(tmp) / "ranknet"
        ranknet.train(directory, seed=derive_seed("ranknet-init", 1) % 2**32, max_new_epochs=1)
        result = ranknet.train(directory, seed=derive_seed("ranknet-init", 1) % 2**32, max_new_epochs=1)
        require(result["epochs_completed"] == 2, "RankNet resume")
        print("RankNet disposable train/calibration fit resumed at epoch 2")


def main():
    import sys
    sys.path.append(str(ROOT / "tests"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", choices=("cpu", "cuda", "auto"), default="cpu")
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--integrity", action="store_true", help="pristine snapshot only, before training")
    parser.add_argument("--reference", action="store_true")
    args = parser.parse_args()
    if args.integrity:
        verify_files(ROOT, hashes(read(ROOT / "SHA256SUMS.txt")))
    device = environment(args.device)
    verify_extended(args.integrity)
    from pc_cpu import verify_panel
    verify_panel(args.integrity)
    if args.smoke or args.reference:
        smoke(device, args.reference)
    print("CURRENTLY_VERIFIED_PASS")


if __name__ == "__main__":
    main()
