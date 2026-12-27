"""Ordered extended study: development first, immutable freeze, then new evaluation.

The declared 17M-interaction budget is never reduced by a time slice. A stopped
process resumes the exact learner and mission checkpoints, rather than restarting
an experiment or treating a partial mission as a completed zero-key result.
"""
from __future__ import annotations
from dataclasses import asdict
from functools import lru_cache
import inspect
import itertools
import json
import os
from pathlib import Path
import random
import sys
import time
import numpy as np

from .io import ROOT, atomic_json, canonical, csv_write, derive_seed, digest, heartbeat, read, sha
from .audit import create_seed_manifest, guard_scenario_generation, verify_release
from .scenario import build, load_tape
from .policies import make_policy
from .runner import run_mission, export_split, online_producer_identity

COVERAGES = (20, 40, 60, 80)
PRIMARY = ("a2c", "dqn", "ppo", "d3qn")
TRAINED = PRIMARY + ("sac",)
METHODS = ("ltr_v1", "eaceg", *PRIMARY, "beam", "mcts", "ranknet", "cem", "sac")


def initialize(run_dir):
    run = Path(run_dir).resolve()
    run.mkdir(parents=True, exist_ok=True)
    path = run / "resolved_protocol.json"
    if not path.exists():
        protocol = read(ROOT / "design" / "benchmark_protocol.json")
        protocol.update(status="IMPLEMENTATION_DEVELOPMENT", selected_profile="extended",
                        scope="User-authorized independent legacy-trajectory planning benchmark",
                        original_stage4="NOT_RUN", original_heldout="NOT_RUN", composable_security_ready=False,
                        training_root_count=64, training_statistics_roots=4,
                        checkpoint_selection="last budget checkpoint for every RL initialization; no best seed selection",
                        rdqn_status="NOT_RUN_PAPER_SPECIFIC_MECHANISMS_UNVERIFIED")
        atomic_json(path, protocol, immutable=True)
    if read(path)["selected_profile"] != "extended":
        raise ValueError("This execution implements one extended panel only")
    create_seed_manifest(run)
    return run


class ScenarioPool:
    def __init__(self, run, role="train"):
        self.run = Path(run)
        self.role = role
        self.manifest = read(self.run / "seed_manifest.json")
        self.entries = self.manifest["roles"][role]
        self.manifest_hash = digest(dict(seed_manifest_sha256=sha(self.run / "seed_manifest.json"), role=role,
                                         scenario_builder_sha256=sha(Path(__file__).with_name("scenario.py")),
                                         coverages=list(COVERAGES),
                                         provider_recipe=inspect.getsource(type(self))))

    @lru_cache(maxsize=8)
    def root(self, index):
        entry = self.entries[index]
        guard_scenario_generation(self.run, self.role, entry["weather_root"])
        folder = self.run / "weather" / entry["weather_root"]
        heartbeat(self.run, "scenario", role=self.role, root_index=index + 1)
        metadata = build(entry["weather_seed"], folder)
        return metadata, folder

    def scenario(self, entry, coverage):
        index = next(i for i, x in enumerate(self.entries) if x["weather_root"] == entry["weather_root"])
        meta, folder = self.root(index)
        return load_tape(folder / meta["tapes"][str(coverage)]), meta

    def __call__(self, episode_index, stream):
        # Each block contains all four coverages of one root; all64 train roots
        # are used before recycling. A2C's four initial streams span all levels.
        serial = int(episode_index) * 4 + int(stream) if int(stream) else int(episode_index) * 4
        # A stream's coverage is fixed but balanced across synchronous A2C.
        # Single-stream learners cycle coverage every episode instead.
        if getattr(self, "streams", 1) == 1:
            serial = int(episode_index)
        root_index = (serial // 4) % len(self.entries)
        coverage = COVERAGES[serial % 4]
        entry = self.entries[root_index]
        tape, _ = self.scenario(entry, coverage)
        return dict(scenario_id=self.scenario_id(entry, coverage), tape=tape)

    @staticmethod
    def scenario_id(entry, coverage):
        from .lifecycle import scenario_id
        return scenario_id(entry, coverage)


def _audit_receipts(run, kind):
    return [read(p) for p in sorted((run / "audit" / kind).glob("*/receipt.json"))]


def audit_stage(run):
    from .audit import lightweight_audit, full_regression
    verify_release()
    for name, producer in (("lightweight", lightweight_audit), ("full_regression", full_regression)):
        receipts = _audit_receipts(run, name)
        if not any(x.get("status") == "CURRENTLY_VERIFIED_PASS" for x in receipts):
            producer(run)
    verification = ROOT / "docs" / "verification" / "weather_calibration.json"
    if not verification.exists():
        from .scenario import verify_representative_calibration
        result = verify_representative_calibration()
        atomic_json(verification, result, immutable=True)
    result = read(verification)
    if result.get("status") != "CURRENTLY_VERIFIED_PASS":
        raise ValueError("Native weather calibration regression failed")
    atomic_json(run / "weather_verification.json", result, immutable=True)


def _identity(run, role, entry, coverage, method, config, rep, rep_id, *, trial_id="main", protocol_id=None):
    from .lifecycle import scenario_id
    core = dict(env_index=entry["index"], coverage_pct=coverage, method=method, rep=rep,
                protocol_id=protocol_id or "DEV-" + sha(run / "resolved_protocol.json"),
                weather_root=entry["weather_root"], scenario_id=scenario_id(entry, coverage),
                config_id=digest(config), rep_id=rep_id, trial_id=trial_id)
    core["cell_id"] = digest(dict(role=role, **core))[:24]
    return core


def smoke_stage(run):
    """Real new-weather diagnostic fits; deliberately distinct from100k trials."""
    path = run / "smoke_complete.json"
    if path.exists():
        if read(path)["status"] != "CURRENTLY_VERIFIED_PASS":
            raise ValueError("Smoke stage failed")
        return read(path)
    from .environment import Environment
    from .training import run_training
    from .neural import sample_from_batch
    pool = ScenarioPool(run, "smoke")
    tapes = []
    for entry in pool.entries:
        for p in COVERAGES:
            tape, _ = pool.scenario(entry, p)
            tapes.append((entry, p, tape))
    def provider(episode, stream):
        entry, p, tape = tapes[(episode * 4 + stream) % len(tapes)]
        return dict(scenario_id=pool.scenario_id(entry, p) + "-diagnostic64", tape=np.asarray(tape[:65]), max_steps=64)
    provider.manifest_hash = digest(dict(manifest=pool.manifest_hash, diagnostic_horizon=64))
    rows = []
    for method in TRAINED:
        config = dict(method=method, seed=derive_seed("smoke-fit", method) % 2**32, target_steps=256,
                      reward="potential", alpha=1.0, before_learning=16, batch=8, replay_capacity=128,
                      checkpoint_every=32, rollout_transitions=64, steps_per_stream=16, minibatch=8,
                      scenario_manifest_hash=provider.manifest_hash, scope="SMOKE_DIAGNOSTIC_NOT_EXTENDED_TRAINING")
        start = time.perf_counter()
        out = run / "smoke_training" / method
        receipt = run_training(config, out, provider)
        rows.append(dict(method=method, actual_steps=receipt["steps"], elapsed_wall_s=time.perf_counter()-start,
                         diagnostic_horizon=64, checkpoint=str(out.relative_to(run)), status=receipt["status"]))
    # All11 policies execute causal actions on all8 fresh smoke scenarios. No
    # diagnostic prefix is inserted into the dev or final mission tables.
    for entry, coverage, tape in tapes:
        environment = Environment(tape)
        obs = environment.observation()
        for method in METHODS:
            if method in TRAINED:
                model = run / "smoke_training" / method / "model.pt"
                config = {"scope": "diagnostic"}
            elif method == "ranknet":
                # Real RankNet fitting belongs to its later stage. Its adapter
                # was tested independently on the supplied original queries.
                continue
            else:
                model = None
                config = {"beam": dict(horizon=1, width=2), "mcts": dict(horizon=3, simulations=16),
                          "cem": dict(horizon=3, population=32, iters=2)}.get(method, {})
            policy = make_policy(method, config, model=model, rng_seed=derive_seed("smoke-act", method, entry["index"], coverage),
                                 train_statistics=dict(ubar=0.5, ebar=140.0) if method in ("beam","mcts","cem") else None)
            # Arbitrary search constants are explicitly smoke-only; production
            # refuses to construct search without measured train statistics.
            record = policy.act(obs)
            if record["selected"] is None or not record["feasible"][record["selected"]]:
                raise ValueError(f"Smoke action invalid: {method}")
    result = dict(status="CURRENTLY_VERIFIED_PASS", real_new_roots=2, coverages=list(COVERAGES),
                  training=rows, selected_profile="extended", scientific_results=False,
                  ranknet="adapter and real-data fit exercised by unit tests; production fit deferred until its ordered stage")
    atomic_json(path, result, immutable=True)
    return result


def train_statistics(run):
    path = run / "train_statistics.json"
    if path.exists():
        return read(path)
    pool = ScenarioPool(run)
    rows = []
    for entry in pool.entries[:4]:
        for p in COVERAGES:
            tape, _ = pool.scenario(entry, p)
            identity = _identity(run, "train_statistics", entry, p, "eaceg", {}, 1, "native-EACEG")
            receipt = run_mission(run, "train_statistics", identity, make_policy("eaceg", {}), tape)
            rows.append(receipt["row"])
    positive = [x["key_gbit"] for x in rows if x["key_gbit"] > 0]
    result = dict(status="CURRENTLY_VERIFIED_PASS", roots=4, missions=len(rows),
                  alpha=float(np.median(positive)) if positive else 1.0,
                  ubar=sum(x["clear_s"] for x in rows)/sum(x["duration_s"] for x in rows),
                  ebar=sum(x["energy_j"] for x in rows)/sum(x["duration_s"] for x in rows),
                  rows=rows, rule="Train-only EACEG positive median key; pooled clear fraction and mean slot energy")
    atomic_json(path, result, immutable=True)
    export_split(run, "train_statistics")
    return result


def fit_trial(run, method, lr, reward, *, final_rep=None, max_new_steps=None, max_seconds=None):
    from .training import run_training
    stats = train_statistics(run)
    pool = ScenarioPool(run)
    pool.streams = 4 if method == "a2c" else 1
    trial = f"lr{lr:g}_{reward}" if final_rep is None else f"rep{final_rep}"
    phase = "pilot" if final_rep is None else "final"
    folder = run / "training" / method / phase / trial
    seed = derive_seed("training", method, "pilot" if final_rep is None else final_rep) % 2**32
    cfg = dict(method=method, lr=float(lr), reward=reward, alpha=stats["alpha"], seed=seed,
               target_steps=100000 if final_rep is None else 1000000, checkpoint_every=1000,
               scenario_manifest_hash=pool.manifest_hash, scope="EXTENDED_100K_PILOT" if final_rep is None else "EXTENDED_1M_FINAL")
    heartbeat(run, "training", method=method, phase=phase, trial=trial, target_steps=cfg["target_steps"])
    start = time.perf_counter()
    receipt = run_training(cfg, folder, pool, max_new_steps=max_new_steps, max_seconds=max_seconds)
    atomic_json(folder / "last_invocation.json", dict(elapsed_wall_s=time.perf_counter()-start, resumed=True,
                                                    actual_steps_total=receipt["steps"], administrative_slice=max_new_steps))
    return folder, receipt


def development_panel(run, method, config, models, trial_id, stats, *, rep_numbers=None, identity_config=None):
    path = run / "development" / "trials" / method / (trial_id + ".json")
    common_config = config if identity_config is None else identity_config
    rep_numbers = list(range(1, len(models) + 1)) if rep_numbers is None else list(rep_numbers)
    if len(rep_numbers) != len(models) or len(set(rep_numbers)) != len(rep_numbers):
        raise ValueError("Development replicate mapping invalid")
    trial_identity = dict(method=method, deployment_config=config, identity_config=common_config,
                          rep_numbers=rep_numbers, trial_id=trial_id, statistics_sha256=digest(stats),
                          producer_sha256=sha(Path(__file__)),
                          online_producer_id=digest(online_producer_identity()),
                          models=[dict(path=str(p.relative_to(run)),sha256=sha(p)) if p else None for p in models])
    if path.exists():
        result = read(path)
        if result["status"] != "complete" or result.get("trial_identity") != trial_identity:
            raise ValueError("Development trial identity changed")
        for row in result["rows"]:
            trajectory = (run / row["trajectory_path"]).resolve()
            if not trajectory.is_relative_to(run.resolve()):
                raise ValueError("Development artifact is outside this run")
            receipt = read(trajectory.parent / "receipt.json")
            if receipt["row"] != row or receipt["identity"] != read(trajectory.parent / "identity.json"):
                raise ValueError("Development receipt identity changed")
            for name, checksum in receipt["artifacts"].items():
                if sha(trajectory.parent / name) != checksum:
                    raise ValueError("Development artifact changed")
        return result
    pool = ScenarioPool(run, "dev")
    rows, latencies = [], []
    from .environment import Environment
    from .runtime import profile_policy
    # Serial100-call warmup and three replay passes are measured separately;
    # every mission receives a newly created/reset policy afterwards.
    initial_tape, _ = pool.scenario(pool.entries[0], 20)
    warmup_obs = Environment(initial_tape).observation()
    for replicate, model in zip(rep_numbers, models, strict=True):
        seed = derive_seed("dev-stream", method, replicate)
        rep_id = sha(model) if model else digest(dict(method=method, config=config, replicate=replicate, stream=seed))
        if method == "ranknet":
            rep_id = digest(dict(model_sha256=sha(model), threshold=config["threshold"]))
        profiler_path = run / "profiling" / "dev_trials" / method / trial_id / f"rep{replicate}"
        if not (profiler_path / "receipt.json").exists():
            profile_policy(make_policy(method, config, model=model, rng_seed=seed, train_statistics=stats),
                           [warmup_obs], profiler_path, warmup=100, replay_passes=3)
        for entry in pool.entries:
            for p in COVERAGES:
                tape, _ = pool.scenario(entry, p)
                mission_seed = derive_seed("dev-search", method, replicate, entry["weather_root"], p)
                policy = make_policy(method, config, model=model, rng_seed=mission_seed, train_statistics=stats)
                identity = _identity(run, "dev", entry, p, method, common_config, replicate, rep_id, trial_id=trial_id)
                receipt = run_mission(run, "dev", identity, policy, tape)
                rows.append(receipt["row"])
                with np.load(run / receipt["row"]["trajectory_path"], allow_pickle=False) as z:
                    latencies.extend(z["latency_ns"].tolist())
                heartbeat(run, "development", method=method, trial=trial_id, completed=len(rows), total=32*len(models))
    result = dict(method=method, config_id=digest(common_config), config=config, identity_config=common_config, status="complete", rows=rows,
                  mean_gbit=float(np.mean([x["key_gbit"] for x in rows])),
                  pooled_p99_ms=float(np.quantile(latencies, .99))/1e6 if latencies else None,
                  trial_id=trial_id, trial_identity=trial_identity,
                  model_paths=[str(p.relative_to(run)) if p else None for p in models])
    atomic_json(path, result, immutable=True)
    export_split(run, "dev")
    return result


def choose_trial(trials):
    if not trials or any(x["status"] != "complete" for x in trials):
        raise ValueError("All prespecified development trials must finish before selection")
    eligible = [x for x in trials if x["pooled_p99_ms"] is not None and x["pooled_p99_ms"] <= 1000]
    if eligible:
        return min(eligible, key=lambda x: (-x["mean_gbit"], x["pooled_p99_ms"], x["config_id"]))
    return min(trials, key=lambda x: (float("inf") if x["pooled_p99_ms"] is None else x["pooled_p99_ms"], -x["mean_gbit"], x["config_id"]))


def _save_selection(run, method, result):
    path = run / "selection.json"
    selected = read(path) if path.exists() else {}
    if method in selected and selected[method] != result:
        raise ValueError("An already selected method cannot change without a new study")
    selected[method] = result
    atomic_json(path, selected)


def rl_family(run, method, stats):
    trials = []
    for lr, reward in itertools.product((1e-4, 3e-4), ("terminal", "potential")):
        folder, receipt = fit_trial(run, method, lr, reward)
        if receipt["steps"] != 100000 or "model_sha256" not in receipt:
            raise ValueError("Pilot did not reach its100000 actual interactions")
        config = dict(lr=lr, reward=reward, architecture="shared128-64-masked-pooling", gamma=1.0)
        trial_id = f"lr{lr:g}_{reward}"
        trial = development_panel(run, method, config, [folder / "model.pt"], trial_id, stats)
        trial["training"] = receipt
        trial["training_receipt"] = str((folder / "progress.json").relative_to(run))
        atomic_json(run / "development" / "trials" / method / (trial_id + ".json"), trial)
        trials.append(trial)
    choice = choose_trial(trials)
    replicates = []
    for rep in range(1, 4):
        folder, receipt = fit_trial(run, method, choice["config"]["lr"], choice["config"]["reward"], final_rep=rep)
        if receipt["steps"] != 1000000 or "model_sha256" not in receipt:
            raise ValueError("Final training budget incomplete")
        replicates.append(dict(rep=rep, model_path=str((folder / "model.pt").relative_to(run)),
                               rep_id=sha(folder / "model.pt"), training_receipt=str((folder / "progress.json").relative_to(run))))
    _save_selection(run, method, dict(config=choice["config"], replicates=replicates,
                    development_trials=[str((run / "development" / "trials" / method / (x["trial_id"]+".json")).relative_to(run)) for x in trials],
                    selected_trial=choice["trial_id"], selection_rule="valid P99<=1000ms then maximum equal-coverage mean, P99, config ID",
                    budget_limited=True))


def native_development(run, stats):
    for method in ("ltr_v1", "eaceg"):
        trial = development_panel(run, method, {}, [None], "native", stats)
        if method == "ltr_v1":
            from .audit import FROZEN_SHA256
            rep_id = FROZEN_SHA256
        else:
            rep_id = digest(dict(method="eaceg", immutable_native=True))
        _save_selection(run, method, dict(config={}, replicates=[dict(rep=1, model_path=None, rep_id=rep_id)],
                        development_trials=[str((run / "development" / "trials" / method / "native.json").relative_to(run))]))


def search_development(run, stats):
    from .screening import screen, evaluate_proxy
    native_path = run / "development" / "trials" / "eaceg" / "native.json"
    screening = screen(run, read(native_path)["rows"], stats, max_states=16)
    # Counterfactual labels remain development-only. Each distinct first action
    # is forced once, then original EACEG continues to its true native end.
    # Keep at least one state from every coverage in the fixed corpus.
    proxy_states = []
    for coverage in COVERAGES:
        candidates = [s for s in screening["states"] if int(s["coverage_pct"]) == coverage]
        if not candidates:
            raise ValueError("Search corpus is missing a coverage stratum")
        proxy_states.append(candidates[0])
    evaluate_proxy(run, proxy_states, None, screening["selected"], stats)
    for method in ("beam", "mcts", "cem"):
        trials = []
        for config in screening["selected"][method]:
            trial_id = digest(config)[:12]
            reps = 1 if method == "beam" else 3
            trials.append(development_panel(run, method, config, [None]*reps, trial_id, stats))
        choice = choose_trial(trials)
        replicates = [dict(rep=rep, model_path=None, rep_id=digest(dict(method=method, config=choice["config"], stream=derive_seed("final-search-stream",method,rep))))
                      for rep in range(1, 2 if method == "beam" else 4)]
        _save_selection(run, method, dict(config=choice["config"], replicates=replicates,
                        development_trials=[str((run/"development"/"trials"/method/(x["trial_id"]+".json")).relative_to(run)) for x in trials],
                        selected_trial=choice["trial_id"], forecast="native cumulative causal inverse advection",
                        utility="train-calibrated clear-slot plus endurance tail", fixed_work=True))


def ranknet_development(run, stats):
    from .ranknet import train, load, calibrate_thresholds
    from .environment import Environment
    from hap_uav_cvqkd.learning.base_features import Observation
    from hap_uav_cvqkd.planning.ltr_eaceg import select
    models = []
    for rep in range(1,4):
        out = run / "training" / "ranknet" / f"rep{rep}"
        receipt = train(out, seed=derive_seed("ranknet-init", rep) % 2**32)
        if receipt["status"] != "ok":
            raise ValueError("RankNet training incomplete")
        models.append(out / "model.pt")
    pool = ScenarioPool(run,"dev")
    reference = read(run / "development" / "trials" / "eaceg" / "native.json")["rows"]
    gates = []
    for model_path in models:
        scorer = load(model_path)
        margins = []
        for row in reference:
            entry = next(e for e in pool.entries if e["weather_root"] == row["weather_root"])
            tape,_ = pool.scenario(entry,row["coverage_pct"])
            with np.load(run / row["trajectory_path"], allow_pickle=False) as z:
                # Prespecified every100th teacher state across all8x4 dev
                # trajectories; observed history only, no new ranking labels.
                slots = range(0,len(z["q"])-1,100)
                for k in slots:
                    from .environment import PolicyObservation, ReadOnlySnapshot
                    q = z["q"][k]
                    obs = PolicyObservation(q,float(z["remaining"][k]),float(z["headings"][k]),k,
                                           int(np.sum(z["actual"][1:k+1]==0)),ReadOnlySnapshot(tape[k],float(k),__import__('hap_uav_cvqkd.resources',fromlist=['config']).config()),
                                           __import__('hap_uav_cvqkd.resources',fromlist=['config']).config())
                    native = Observation(obs.q,obs.remaining_j,obs.heading_rad,obs.slot,obs.past_clear_slots)
                    record = select(native,obs.current,scorer,kind="hybrid",policy=1,horizon=1,schema="compact",threshold=0)
                    if record["AI_index"] != record["baseline_index"]:
                        margins.append(record["rank_margin"])
        choices = calibrate_thresholds(margins)
        for item in choices:
            if not np.isfinite(item["threshold"]): item["threshold"]="inf"
        gates.append(choices)
    atomic_json(run / "development" / "ranknet_gate_grid.json", gates, immutable=True)
    trials = []
    for i, fraction in enumerate((0,.25,.5,.75,1)):
        config = dict(target_override_fraction=fraction, gate="native strict rank margin; per-replicate dev quantile", architecture="64-32-1")
        # Per-model score scales differ. Store thresholds as deployment
        # preprocessing, never in the common method config_id.
        rows, latencies = [], []
        for rep,model in enumerate(models,1):
            variant = dict(config,threshold=gates[rep-1][i]["threshold"])
            trial = development_panel(run,"ranknet",variant,[model],f"gate{i}_rep{rep}",stats,
                                      rep_numbers=[rep],identity_config=config)
            for row in trial["rows"]:
                rows.append(row)
                with np.load(run/row["trajectory_path"],allow_pickle=False) as z: latencies.extend(z["latency_ns"].tolist())
        trial = dict(method="ranknet",config_id=digest(config),config=config,status="complete",rows=rows,
                     mean_gbit=float(np.mean([r["key_gbit"] for r in rows])),pooled_p99_ms=float(np.quantile(latencies,.99))/1e6,
                     trial_id=f"gate{i}")
        atomic_json(run/"development"/"trials"/"ranknet"/(f"gate{i}.json"),trial,immutable=True)
        trials.append(trial)
    choice = choose_trial(trials)
    i = int(choice["trial_id"][4:])
    replicates = [dict(rep=rep,model_path=str(model.relative_to(run)),rep_id=digest(dict(model_sha256=sha(model),threshold=gates[rep-1][i]["threshold"])),
                       threshold=gates[rep-1][i]["threshold"],training_receipt=str((model.parent/"receipt.json").relative_to(run)))
                  for rep,model in enumerate(models,1)]
    _save_selection(run,"ranknet",dict(config=choice["config"],replicates=replicates,
                    development_trials=[str((run/"development"/"trials"/"ranknet"/(x["trial_id"]+".json")).relative_to(run)) for x in trials],
                    selected_trial=choice["trial_id"],offline_dataset="unchanged942/96 original rows"))


def export_selected_development(run, stats):
    """One declared configuration and final checkpoint panel per method.

    Final RL checkpoint health checks use already exposed development roots.
    They never change configurations, checkpoints or initialization selection.
    The full tuning ledger remains intact in dev_missions.csv.
    """
    import csv
    import gzip
    selection = read(run/"selection.json")
    if set(selection) != set(METHODS):
        raise ValueError("All11 methods must be selected before exporting their common DEV panel")
    rows, panels = [], {}
    for method in METHODS:
        entry = selection[method]
        if method in TRAINED:
            models = [run/r["model_path"] for r in sorted(entry["replicates"],key=lambda r:r["rep"])]
            trial = development_panel(run,method,entry["config"],models,"final_checkpoints_descriptive",stats)
            panels[method] = "development/trials/"+method+"/final_checkpoints_descriptive.json"
        else:
            candidates = [read(run/p) for p in entry["development_trials"]]
            chosen = choose_trial(candidates)
            trial = chosen
            panels[method] = next(p for p in entry["development_trials"] if read(run/p)["config_id"]==chosen["config_id"])
        rows.extend(trial["rows"])
    csv_write(run/"dev_selected_missions.csv",rows)
    temp = run/"dev_selected_decisions.tmp.csv.gz"
    fields = ("env_index","coverage_pct","method","rep","protocol_id","scenario_id","rep_id","slot","latency_ns","fallback","mode")
    with gzip.open(temp,"wt",encoding="utf-8",newline="") as target:
        writer = csv.DictWriter(target,fieldnames=fields,extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            trajectory = run/row["trajectory_path"]
            with gzip.open(trajectory.parent/"decisions.csv.gz","rt",encoding="utf-8",newline="") as source:
                for decision in csv.DictReader(source):writer.writerow(decision)
    os.replace(temp,run/"dev_selected_decisions.csv.gz")
    result = dict(status="CURRENTLY_VERIFIED_PASS",panels=panels,missions=len(rows),
                  rule="All final checkpoints retained; exposed DEV health checks cannot alter selection",
                  files={name:sha(run/name) for name in ("dev_selected_missions.csv","dev_selected_decisions.csv.gz")},
                  independent_confirmation=False)
    atomic_json(run/"development"/"final_selected_panels.json",result,immutable=True)
    return result


def evaluate_stage(run):
    from .lifecycle import verify_lock
    lock = verify_lock(run)
    pool = ScenarioPool(run,"evaluation")
    selection = read(run/"selection.json")
    stats=read(run/"train_statistics.json")
    import csv
    with (run/"plan.csv").open(encoding="utf-8",newline="") as f: schedule=list(csv.DictReader(f))
    for i,job in enumerate(schedule,1):
        method=job["method"]; rep=int(job["rep"]); coverage=int(job["coverage_pct"])
        entry=next(e for e in pool.entries if e["index"]==int(job["env_index"]))
        tape,_=pool.scenario(entry,coverage)
        selected=selection[method]; replicate=next(x for x in selected["replicates"] if x["rep"]==rep)
        config=dict(selected["config"])
        if method=="ranknet":config["threshold"]=replicate["threshold"]
        model=run/replicate["model_path"] if replicate["model_path"] else None
        policy=make_policy(method,config,model=model,rng_seed=derive_seed("final-search",method,rep,entry["weather_root"],coverage),train_statistics=stats)
        identity=_identity(run,"evaluation",entry,coverage,method,selected["config"],rep,replicate["rep_id"],protocol_id=lock["protocol_id"])
        run_mission(run,"evaluation",identity,policy,tape)
        export_split(run,"evaluation")
        heartbeat(run,"evaluation",completed=i,total=len(schedule))


def run_all(run_dir):
    from filelock import FileLock
    run=initialize(run_dir)
    with FileLock(str(run/"worker.lock"),timeout=0):
        try:
            from .lifecycle import freeze_protocol, verify_lock
            from .reporting import write_reports
            if (run/"artifact_manifest.json").exists():
                verify_lock(run)
                return write_reports(run,finalize=True)
            if not (run/"protocol.lock.json").exists():
                heartbeat(run,"audit")
                audit_stage(run)
                smoke_stage(run)
                stats=train_statistics(run)
                native_development(run,stats)
                for method in PRIMARY:rl_family(run,method,stats)
                search_development(run,stats)
                ranknet_development(run,stats)
                rl_family(run,"sac",stats)
                export_selected_development(run,stats)
                from .runtime import profile_selected, run_deadline_selected
                heartbeat(run,"controlled_runtime",scope="common development-state corpus; training suspended")
                profile_selected(run)
                heartbeat(run,"deadline_diagnostics",scope="separate DEV-only closed-loop deployment variants")
                run_deadline_selected(run)
                freeze_protocol(run)
            else:
                # A frozen-study resume never revisits training, selection,
                # thresholds or exposed-development outputs.
                verify_lock(run)
            evaluate_stage(run)
            from .analysis import analyze
            from .plots import plots
            analyze(run,profile="extended")
            plots(run)
            atomic_json(run/"final_source_verification.json",verify_release(),immutable=True)
            write_reports(run,finalize=True)
            heartbeat(run,"complete",status="CURRENTLY_VERIFIED_PASS",original_stage4="NOT_RUN")
            queue = ROOT / "followup_queue.json"
            if queue.exists():
                atomic_json(run/"stage2_ready.json",dict(status="READY_TO_START_SEPARATE_STAGE_2",
                            request_sha256=read(queue)["request_sha256"], prerequisite_run=str(run),
                            protocol_lock_sha256=sha(run/"protocol.lock.json"),
                            preserve_current_experiments=True, original_stage4="NOT_RUN"),immutable=True)
        except BaseException as exc:
            import uuid
            failure_id = str(time.time_ns())+"-"+uuid.uuid4().hex[:8]
            atomic_json(run/"failures"/(failure_id+".json"),dict(
                status="ADMINISTRATIVE_PAUSE" if isinstance(exc,KeyboardInterrupt) else "FAILED",
                error_type=type(exc).__name__,error=str(exc),
                classification="infrastructure_same_seed_retry" if isinstance(exc,OSError) else "review_required",
                prior_progress=read(run/"progress.json") if (run/"progress.json").exists() else None,
                replaces_missing_results_with_zero=False),immutable=True)
            heartbeat(run,"paused_or_failed",error_type=type(exc).__name__,error=str(exc),
                      resume=f".\\.venv\\Scripts\\python.exe -B -m hap_benchmark.cli resume --run runs/{run.name}")
            raise
