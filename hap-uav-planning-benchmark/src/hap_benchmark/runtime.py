"""Serial fixed-state timing and explicitly separate deadline deployment variants.

Main scientific missions remain fixed-work. Deadline variants use a resident
spawned worker so an uninterruptible late forward/search cannot delay choosing
a fallback in the calling process. This is measured software scheduling, not
an operating-system hard-real-time or onboard guarantee.
"""
from __future__ import annotations

import copy
from dataclasses import asdict, dataclass
import importlib
import importlib.metadata
import json
import multiprocessing as mp
import os
from pathlib import Path
import platform
import sys
import time

import numpy as np

from hap_uav_cvqkd.energy import IEEE2019
from hap_uav_cvqkd.cloud.information import fixed_choice
from hap_uav_cvqkd.cloud.geometry import DemoConfig

from .environment import Environment, KMAX, candidate_record, observation_state, observation_from_state
from .io import atomic_json, csv_write, derive_seed, digest, peak_rss_bytes, read, sha

BUDGETS_MS = (10, 50, 100, 500, 1000)


def _synchronize():
    # Do not import Torch into native-only timing workers just to check CUDA.
    torch = sys.modules.get("torch")
    if torch is not None and torch.cuda.is_available():
        torch.cuda.synchronize()


def validate_record(obs, record):
    """Charge independent native physical checks before accepting an action."""
    j = record.get("selected")
    if j is None:
        if np.asarray(record["feasible"], bool).any():
            raise ValueError("Policy omitted an available physical action")
        return None
    j = int(j)
    if not 0 <= j < len(record["q"]) or not bool(record["feasible"][j]):
        raise ValueError("Policy returned an infeasible candidate")
    q = np.asarray(record["q"][j], float)
    if q.shape != (2,) or not np.isfinite(q).all() or np.any(q < 0) or np.any(q > obs.cfg.side_m):
        raise ValueError("Invalid candidate geography")
    distance = float(np.linalg.norm(q - obs.q))
    speed = distance / obs.cfg.dt_s
    energy = float(record["E"][j])
    if speed > obs.cfg.vmax_m_s + 1e-8 or not np.isfinite(energy) or energy < 0 or energy > obs.remaining_j:
        raise ValueError("Invalid candidate speed or energy")
    native = float(obs.cfg.dt_s * IEEE2019.power(speed))
    if not np.isclose(energy, native, rtol=3e-13, atol=3e-9):
        raise ValueError("Candidate energy differs from native propulsion")
    return j


def hardware():
    versions = {}
    for package in ("numpy", "scipy", "xgboost", "scikit-learn", "torch", "hap-uav-cvqkd"):
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            pass
    torch = sys.modules.get("torch")
    affinity = None
    if hasattr(os, "sched_getaffinity"):
        affinity = sorted(os.sched_getaffinity(0))
    ram_bytes = None
    if platform.system() == "Windows":
        import ctypes
        class MemoryStatus(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (name, ctypes.c_ulonglong) for name in ("physical", "available", "pagefile", "available_pagefile", "virtual", "available_virtual", "extended")]
        memory = MemoryStatus(); memory.length = ctypes.sizeof(memory)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory)):
            ram_bytes = int(memory.physical)
    elif hasattr(os, "sysconf"):
        try:
            ram_bytes = int(os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE"))
        except (ValueError, OSError):
            pass
    return dict(
        platform=platform.platform(), processor=platform.processor(), machine=platform.machine(),
        logical_cpus=os.cpu_count(), affinity=affinity, ram_bytes=ram_bytes, python=sys.version, executable=sys.executable,
        packages=versions, thread_environment={k: os.environ.get(k) for k in
            ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS")},
        torch_threads=torch.get_num_threads() if torch is not None else None,
        cuda_available=bool(torch is not None and torch.cuda.is_available()),
        power_mode="not programmatically verified", batch_uavs=1,
        peak_rss_bytes=peak_rss_bytes(), timer="time.perf_counter_ns",
        sensing_communication_margin="unmeasured; compute-only claims",
    )


def _resident_model_bytes(policy):
    """Resident inference parameter payload, separately from process peak RSS."""
    learner = getattr(policy, "learner", None)
    net = getattr(learner, "net", None)
    if net is not None:
        return int(sum(value.numel() * value.element_size() for value in net.state_dict().values()))
    model = getattr(policy, "model", None)
    if model is not None and hasattr(model, "get_booster"):
        return len(model.get_booster().save_raw(raw_format="ubj"))
    net = getattr(model, "net", None)
    if net is not None:
        return int(sum(value.numel() * value.element_size() for value in net.state_dict().values()))
    return None


def summarize_latency(rows):
    """Quantiles of raw accepted decision calls; never average mission P99s."""
    rows = list(rows)
    raw = np.asarray([int(row["latency_ns"]) for row in rows if row.get("decision_kind", "action") == "action"], np.int64)
    n = len(raw)
    fallback_count = sum(int(row.get("fallback", 0)) for row in rows if row.get("decision_kind", "action") == "action")
    result = dict(calls=n, terminal_checks=len(rows) - n, fallback_count=fallback_count,
                  fallback_rate=fallback_count / n if n else None)
    if n:
        values = [float(raw.mean()) / 1e6, *map(float, np.quantile(raw, [.5, .95, .99, 1.0]) / 1e6)]
    else:
        values = [None] * 5
    result.update(zip(("mean_ms", "median_ms", "p95_ms", "p99_ms", "max_ms"), values))
    for budget in BUDGETS_MS:
        misses = int(np.sum(raw > budget * 1_000_000))
        result[f"misses_{budget}ms"] = misses
        result[f"miss_rate_{budget}ms"] = misses / n if n else None
    return result


def profile_policy(policy, observations, output=None, *, warmup=100, replay_passes=3, cold_start_ns=None):
    """Time complete resident policy calls on the SAME causal dev-state corpus.

    Policies reset after warm-up and before every replay pass. Profiling repeats
    are timing observations, not independent weather/performance samples. The
    caller must suspend training and other numerical jobs before measurement.
    Use ``profile_spec`` for a fresh process and separately measured model load.
    """
    observations = tuple(observations)
    if not observations or warmup < 100 or replay_passes != 3:
        raise ValueError("Need dev states, at least100 warmups and exactly3 replay passes")
    target = None if output is None else Path(output)
    if target is not None:
        target.mkdir(parents=True, exist_ok=False)
    initial = copy.deepcopy(policy.state_dict())
    for i in range(warmup):
        obs = observations[i % len(observations)]
        validate_record(obs, policy.act(obs))
    _synchronize()
    policy.load_state_dict(copy.deepcopy(initial))
    rows = []
    for pass_index in range(replay_passes):
        policy.load_state_dict(copy.deepcopy(initial))
        for state_index, obs in enumerate(observations):
            _synchronize()
            began = time.perf_counter_ns()
            record = policy.act(obs)
            j = validate_record(obs, record)
            _synchronize()
            elapsed = time.perf_counter_ns() - began
            rows.append(dict(
                replay_pass=pass_index + 1, state_index=state_index, observation_slot=obs.slot,
                latency_ns=elapsed, mode="fixed_dev_replay", decision_kind="action" if j is not None else "terminal_check",
                action_id=j, candidate_count=len(record["q"]), feasible_count=int(np.asarray(record["feasible"]).sum()),
                dense=int(record.get("dense_search_used", record.get("dense_search", False))),
            ))
    policy.load_state_dict(copy.deepcopy(initial))
    report = dict(
        status="CURRENTLY_VERIFIED_PASS", mode="fixed_dev_replay", rows=rows,
        summary=summarize_latency(rows), warmup_calls=warmup, replay_passes=replay_passes,
        cold_start_ns=cold_start_ns, resident_model_bytes=_resident_model_bytes(policy),
        hardware=hardware(), policy_type=type(policy).__module__ + "." + type(policy).__name__,
        information="current native observations only", independent_performance_samples=False,
        scope="serial local compute latency; not onboard or hard-real-time evidence",
    )
    if target is not None:
        csv_write(target / "raw_latency.csv", rows)
        report["artifacts"] = {"raw_latency.csv": sha(target / "raw_latency.csv")}
        atomic_json(target / "receipt.json", {k: v for k, v in report.items() if k != "rows"}, immutable=True)
    return report


def _make_policy(spec):
    """Spec is local frozen code/config, never an untrusted external payload."""
    if "factory" in spec:
        # Useful for local hardware probes and controlled scheduling unit tests.
        module, attribute = spec["factory"].split(":", 1)
        return getattr(importlib.import_module(module), attribute)(spec)
    from .policies import make_policy
    return make_policy(spec["method"], spec.get("config", {}), model=spec.get("model"),
                       rng_seed=int(spec.get("rng_seed", 0)), train_statistics=spec.get("train_statistics"))


def _profile_worker(connection, spec, states, cfg, output, warmup, replay_passes):
    try:
        began = time.perf_counter_ns()
        policy = _make_policy(spec)
        cold = time.perf_counter_ns() - began
        native_cfg = DemoConfig(**cfg)
        observations = [observation_from_state(state, native_cfg) for state in states]
        result = profile_policy(policy, observations, output, warmup=warmup, replay_passes=replay_passes, cold_start_ns=cold)
        connection.send(dict(ok=True, report={k: v for k, v in result.items() if k != "rows"}))
    except BaseException as exc:
        connection.send(dict(ok=False, error=repr(exc)))
    finally:
        connection.close()


def profile_spec(spec, observations, output, *, warmup=100, replay_passes=3, timeout_s=3600):
    """One fresh resident worker; invoke serially after stopping training."""
    observations = tuple(observations)
    if not observations:
        raise ValueError("Empty profiling corpus")
    cfg = asdict(observations[0].cfg)
    if any(asdict(obs.cfg) != cfg for obs in observations):
        raise ValueError("Profiling corpus configurations differ")
    context = mp.get_context("spawn")
    parent, child = context.Pipe()
    worker = context.Process(target=_profile_worker, args=(child, spec, [observation_state(obs) for obs in observations], cfg, str(output), warmup, replay_passes))
    worker.start(); child.close()
    try:
        if not parent.poll(timeout_s):
            raise TimeoutError("Serial profiling worker exceeded the explicit runtime limit")
        result = parent.recv()
        if not result["ok"]:
            raise RuntimeError("Serial profiling failed: " + result["error"])
        return result["report"]
    finally:
        parent.close()
        worker.join(timeout=1)
        if worker.is_alive():
            worker.terminate(); worker.join(timeout=1)


def _compact_record(record):
    """Transmit the chosen action, keeping native ID/counts as audit metadata.

    The worker still generates and scores the complete original candidate set.
    Compact transfer reduces IPC; it does not prune actions before selection.
    """
    j = record["selected"]
    if j is None:
        return dict(q=np.empty((0, 2)), E=np.empty(0), D=np.empty(0), d=np.empty(0), angle=np.empty(0),
                    feasible=np.zeros(0, bool), candidate_predicted_blockage=np.empty(0, np.int8), selected=None,
                    native_action_id=None, native_candidate_count=len(record["q"]))
    j = int(j)
    compact = {name: np.asarray(record[name])[j:j+1].copy() for name in
               ("q", "E", "D", "d", "angle", "feasible", "candidate_predicted_blockage")}
    compact.update(selected=0, native_action_id=j, native_candidate_count=len(record["q"]),
                   native_feasible_count=int(np.asarray(record["feasible"]).sum()),
                   dense_search_used=bool(record.get("dense_search_used", record.get("dense_search", False))))
    return compact


def _deadline_worker(connection, spec):
    try:
        start = time.perf_counter_ns()
        policy = _make_policy(spec)
        initial = copy.deepcopy(policy.state_dict())
        connection.send(dict(kind="ready", cold_start_ns=time.perf_counter_ns() - start, pid=os.getpid()))
        while True:
            request = connection.recv()
            if request["kind"] == "close":
                return
            policy.load_state_dict(copy.deepcopy(initial))
            obs = observation_from_state(request["observation"], DemoConfig(**request["cfg"]))
            rng = np.random.default_rng(request["rng_seed"])
            record = policy.act(obs, rng=rng)
            validate_record(obs, record)
            connection.send(dict(kind="result", request_id=request["request_id"], record=_compact_record(record)))
    except (EOFError, BrokenPipeError):
        pass
    except BaseException as exc:
        try:
            connection.send(dict(kind="error", error=repr(exc)))
        except (EOFError, BrokenPipeError):
            pass
    finally:
        connection.close()


@dataclass(frozen=True)
class DeadlineResult:
    record: dict | None
    latency_ns: int
    budget_ns: int
    fallback: bool
    status: str
    dispatched: bool
    late_results_discarded: int


class DeadlineController:
    """Resident-worker deadline variant with a timed common native fallback.

    Late results are NEVER accepted. Every call's stateless RNG derives from
    its observed state and the locked policy stream, so discarded work cannot
    advance a later call's stochastic stream. A busy worker receives no queue
    of stale observations. The parent may immediately use a timely fallback.
    """

    def __init__(self, spec, *, startup_timeout_s=120, reserve_ms=.5):
        self.spec = copy.deepcopy(spec)
        self.reserve_ns = max(0, int(float(reserve_ms) * 1e6))
        context = mp.get_context("spawn")
        self.connection, child = context.Pipe()
        self.worker = context.Process(target=_deadline_worker, args=(child, self.spec))
        self.worker.start(); child.close()
        self.busy, self.sequence, self.closed = False, 0, False
        if not self.connection.poll(startup_timeout_s):
            self.close()
            raise TimeoutError("Deadline policy startup failed")
        ready = self.connection.recv()
        if ready.get("kind") != "ready":
            self.close()
            raise RuntimeError("Deadline policy initialization: " + repr(ready))
        self.startup = ready

    def _drain(self):
        discarded = 0
        while self.connection.poll():
            result = self.connection.recv()
            self.busy = False
            if result["kind"] == "error":
                raise RuntimeError("Deadline policy worker failed: " + result["error"])
            if result["kind"] != "result":
                raise RuntimeError("Unexpected deadline worker response")
            discarded += 1
        return discarded

    def decide(self, obs, budget_ms):
        budget_ns = int(float(budget_ms) * 1e6)
        if self.closed or budget_ns <= 0:
            raise ValueError("Live controller and positive budget required")
        start = time.perf_counter_ns()
        limit = start + budget_ns
        discarded = self._drain()
        record = candidate_record(obs)
        record["selected"] = fixed_choice(record, 2, record["feasible"])
        validate_record(obs, record)
        fallback = _compact_record(record)
        # No response is invented when even the common fallback missed its deadline.
        if time.perf_counter_ns() >= limit:
            return DeadlineResult(None, time.perf_counter_ns() - start, budget_ns, False, "no_valid_response", False, discarded)
        if fallback["selected"] is None:
            return DeadlineResult(fallback, time.perf_counter_ns() - start, budget_ns, False, "terminal_check", False, discarded)
        result = fallback
        use_fallback, dispatched = True, False
        if not self.busy:
            self.sequence += 1
            minimal = observation_state(obs)
            # The mask hash is observed data, never a weather root or seed.
            import hashlib
            seed = derive_seed("deadline-policy", self.spec.get("rng_seed", 0), obs.slot,
                               hashlib.sha256(minimal["mask_packed"]).hexdigest(), minimal["q"])
            self.connection.send(dict(kind="act", request_id=self.sequence, observation=minimal,
                                      cfg=asdict(obs.cfg), rng_seed=seed))
            self.busy, dispatched = True, True
            available_ns = limit - self.reserve_ns - time.perf_counter_ns()
            if available_ns > 0 and self.connection.poll(available_ns / 1e9):
                response = self.connection.recv()
                self.busy = False
                if response["kind"] == "error":
                    raise RuntimeError("Deadline policy worker failed: " + response["error"])
                if response.get("request_id") != self.sequence:
                    raise RuntimeError("Stale deadline result was not discarded")
                if time.perf_counter_ns() < limit:
                    validate_record(obs, response["record"])
                    result, use_fallback = response["record"], False
                else:
                    discarded += 1
        elapsed = time.perf_counter_ns() - start
        if elapsed > budget_ns:
            return DeadlineResult(None, elapsed, budget_ns, False, "no_valid_response", dispatched, discarded)
        return DeadlineResult(result, elapsed, budget_ns, use_fallback, "fallback" if use_fallback else "policy", dispatched, discarded)

    def settle_between_slots(self, available_s):
        """Let background work finish during modeled post-commit slot time.

        This wait occurs AFTER an action is applied, is separately logged, and
        is bounded by the native slot interval. If the worker remains busy,
        the next call uses the same common fallback without queuing stale work.
        """
        began = time.perf_counter_ns()
        if self.busy and available_s > 0:
            self.connection.poll(float(available_s))
        discarded = self._drain()
        return dict(background_wait_ns=time.perf_counter_ns() - began, late_results_discarded=discarded, busy=self.busy)

    def close(self):
        if getattr(self, "closed", False):
            return
        self.closed = True
        try:
            if not self.busy and self.worker.is_alive():
                self.connection.send(dict(kind="close"))
        except (EOFError, BrokenPipeError, OSError):
            pass
        self.connection.close()
        self.worker.join(timeout=.2)
        if self.worker.is_alive():
            self.worker.terminate(); self.worker.join(timeout=1)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


def run_deadline_mission(output, identity, policy_spec, tape, budget_ms, *, max_steps=KMAX):
    """Separate DEV closed-loop artifact; never infer yield by dropping late slots.

    A no-response event aborts the diagnostic and has ``key_gbit=None`` rather
    than a fabricated zero or a falsely energy-limited full-mission score.
    Spawn/model cold start is outside online timing and reported separately.
    """
    if identity.get("split", "development") not in ("development", "smoke"):
        raise ValueError("Deadline sweeps are development-only in this protocol")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    atomic_json(output / "identity.json", dict(identity, policy_spec=policy_spec, budget_ms=budget_ms), immutable=True)
    environment = Environment(tape, max_steps=max_steps)
    decisions = []
    status = "ok"
    no_response = None
    controller = None
    cold_start = None
    error = None
    try:
        controller = DeadlineController(policy_spec)
        cold_start = controller.startup
        while not environment.done:
            obs = environment.observation()
            began = time.perf_counter_ns()
            answer = controller.decide(obs, budget_ms)
            # The outer timer charges Python return/dispatch overhead as well.
            outer_ns = time.perf_counter_ns() - began
            if answer.record is None or outer_ns > answer.budget_ns:
                status = "deadline_no_valid_response"
                no_response = dict(slot=obs.slot + 1, outer_latency_ns=outer_ns, controller_status=answer.status)
                break
            record = answer.record
            j = record["selected"]
            # All physical validation was already timed inside decide().
            _, _, _, info = environment.step(record, j)
            if j is not None:
                decisions.append(dict(slot=environment.slot, mode="enforced_deadline", latency_ns=outer_ns,
                    budget_ms=budget_ms, fallback=int(answer.fallback), native_action_id=record.get("native_action_id"),
                    q_x=float(environment.q[0]), q_y=float(environment.q[1]), energy_j=info["energy_j"],
                    actual_blockage=info["actual_blocked"], dispatched=int(answer.dispatched),
                    late_results_discarded=answer.late_results_discarded))
            if not environment.done:
                # Advance exogenous physical slots without an unnecessary full
                # second sleep once background work has completed. Any actual
                # wait is post-commit work and separately recorded.
                background = controller.settle_between_slots(max(0.0, obs.cfg.dt_s - (time.perf_counter_ns() - began) / 1e9))
                if decisions:
                    decisions[-1].update(background)
    except Exception as exc:
        # A software/infrastructure failure stays visible and cannot become a
        # successful zero-key mission or a silently removed low-yield result.
        status, error = "crash", repr(exc)
    finally:
        if controller is not None:
            controller.close()
    arrays = environment.arrays()
    np.savez_compressed(output / "trajectory.npz", **arrays)
    if decisions:
        csv_write(output / "decisions.csv", decisions)
    metrics = environment._finish_info() if environment.done else None
    receipt = dict(status=status, identity=identity, mode="enforced_deadline", budget_ms=budget_ms,
        mission_complete=environment.done, completed_slots=environment.slot,
        key_gbit=None if metrics is None else metrics["key_gbit"], metrics=metrics,
        diagnostic_horizon=max_steps != KMAX, no_response=no_response, cold_start=cold_start, error=error,
        hardware=hardware(), decision_summary=summarize_latency(decisions),
        rng_variant="stateless per observed-state policy stream; late results discarded",
        background_schedule="post-commit worker wait bounded by remaining native slot interval",
        hard_real_time_established=False)
    receipt["artifacts"] = {name: sha(output / name) for name in ("trajectory.npz", "decisions.csv") if (output / name).exists()}
    atomic_json(output / "receipt.json", receipt, immutable=True)
    return receipt


SELECTED_METHODS = ("ltr_v1", "eaceg", "a2c", "dqn", "ppo", "d3qn", "beam", "mcts", "ranknet", "cem", "sac")


def _inside_run(run, relative):
    result = (run / relative).resolve()
    if not result.is_relative_to(run):
        raise ValueError("Selected artifact escapes the benchmark run")
    return result


def _selected_specs(run):
    """Require the entire selected extended panel, before any profiling begins."""
    selection = read(run / "selection.json")
    if set(selection) != set(SELECTED_METHODS):
        raise ValueError("Selected runtime requires the complete11-method extended panel")
    statistics = read(run / "train_statistics.json")
    if statistics.get("status") != "CURRENTLY_VERIFIED_PASS":
        raise ValueError("Unverified train-only search statistics")
    specs = []
    for method in SELECTED_METHODS:
        item = selection[method]
        replicates = sorted(item["replicates"], key=lambda x: int(x["rep"]))
        expected = [1] if method in ("ltr_v1", "eaceg", "beam") else [1, 2, 3]
        if [int(row["rep"]) for row in replicates] != expected:
            raise ValueError("Incomplete selected checkpoint/stream panel: " + method)
        for replicate in replicates:
            config = copy.deepcopy(item["config"])
            if method == "ranknet":
                config["threshold"] = replicate["threshold"]
            relative = replicate.get("model_path")
            model = _inside_run(run, relative) if relative else None
            if method in ("a2c", "dqn", "ppo", "d3qn", "ranknet", "sac") and model is None:
                raise ValueError("Selected trained checkpoint is missing: " + method)
            checksum = sha(model) if model is not None else None
            if method in ("a2c", "dqn", "ppo", "d3qn", "sac") and checksum != replicate["rep_id"]:
                raise ValueError("Selected deployment checkpoint hash changed")
            specs.append(dict(method=method, rep=int(replicate["rep"]), rep_id=replicate["rep_id"],
                config=config, common_config=item["config"], model=None if model is None else str(model),
                model_sha256=checksum, model_bytes=None if model is None else model.stat().st_size,
                rng_seed=derive_seed("selected-runtime", method, int(replicate["rep"])),
                train_statistics={key: statistics[key] for key in ("ubar", "ebar")}))
    return specs


def _selected_corpus(run):
    """Reuse the prespecified dev corpus; never choose states from test outcomes."""
    from .screening import build_state_corpus, state_observation
    source = run / "development" / "search_screening" / "state_corpus.json"
    if source.exists():
        corpus = read(source)
    else:
        native = read(run / "development" / "trials" / "eaceg" / "native.json")
        rows = native.get("rows", [])
        roots = {row["weather_root"] for row in rows}
        pairs = {(row["weather_root"], int(row["coverage_pct"])) for row in rows}
        if native.get("status") != "complete" or len(roots) != 8 or len(pairs) != 32 or len(rows) != 32:
            raise ValueError("Profiling corpus needs all32 complete native EACEG development missions")
        corpus = dict(schema="selected-runtime-corpus-v1", states=build_state_corpus(run, rows, max_states=16),
                      native_development_sha256=sha(run / "development" / "trials" / "eaceg" / "native.json"))
    states = corpus["states"]
    allowed = {entry["weather_root"] for entry in read(run / "seed_manifest.json")["roles"]["dev"]}
    if any(state["weather_root"] not in allowed for state in states):
        raise ValueError("Runtime corpus contains a nondevelopment weather root")
    if {int(s["coverage_pct"]) for s in states} != {20, 40, 60, 80} or {int(s["battery_stage"]) for s in states} != {0, 1, 2}:
        raise ValueError("Runtime corpus lacks required coverage/battery strata")
    checked = {}
    for state in states:
        trajectory = _inside_run(run, state["trajectory_path"])
        if trajectory not in checked:
            checked[trajectory] = sha(trajectory)
        if checked[trajectory] != state["trajectory_sha256"]:
            raise ValueError("Runtime development trajectory changed")
    observations = [state_observation(run, state) for state in states]
    corpus["generator_branches_observed"] = sorted({bool(candidate_record(obs)["dense_search_used"]) for obs in observations})
    corpus["state_selection_uses_yield_or_latency"] = False
    return corpus, observations


def profile_selected(run_dir):
    """Fresh serial profiling of every locked checkpoint on the common DEV corpus.

    Resume accepts successful hash-bound receipts only. Incomplete attempts
    remain under their own names and are never silently overwritten.
    """
    run = Path(run_dir).resolve()
    specs = _selected_specs(run)
    corpus, observations = _selected_corpus(run)
    folder = run / "profiling" / "selected"
    identity = dict(schema="selected-serial-runtime-v1", selection_sha256=sha(run / "selection.json"),
        train_statistics_sha256=sha(run / "train_statistics.json"), corpus=corpus,
        runtime_sha256=sha(Path(__file__)), warmup_calls=100, replay_passes=3,
        order=[dict(method=s["method"], rep=s["rep"], rep_id=s["rep_id"]) for s in specs])
    atomic_json(folder / "identity.json", identity, immutable=True)
    summaries = []
    for spec in specs:
        target = folder / spec["method"] / f"rep{spec['rep']}"
        spec_identity = dict(runtime_identity=digest(identity), spec=spec)
        if (target / "receipt.json").exists():
            if read(target / "identity.json") != spec_identity:
                raise ValueError("Selected runtime resume identity changed")
            receipt = read(target / "receipt.json")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            index = 1
            while target.with_name(target.name + f".attempt{index}").exists():
                index += 1
            attempt = target.with_name(target.name + f".attempt{index}")
            try:
                profile_spec(spec, observations, attempt, warmup=100, replay_passes=3)
                atomic_json(attempt / "identity.json", spec_identity, immutable=True)
                os.replace(attempt, target)
                receipt = read(target / "receipt.json")
            except BaseException as exc:
                attempt.mkdir(parents=True, exist_ok=True)
                atomic_json(attempt / "failure.json", dict(status="FAILED", identity=spec_identity, error=repr(exc)), immutable=True)
                raise
        if receipt.get("status") != "CURRENTLY_VERIFIED_PASS":
            raise ValueError("Selected profiling receipt did not pass")
        for name, checksum in receipt.get("artifacts", {}).items():
            if sha(target / name) != checksum:
                raise ValueError("Selected raw profiling artifact changed")
        summaries.append(dict(method=spec["method"], rep=spec["rep"], rep_id=spec["rep_id"],
            model_bytes=spec["model_bytes"], resident_model_bytes=receipt.get("resident_model_bytes"),
            peak_rss_bytes=receipt["hardware"]["peak_rss_bytes"], cold_start_ns=receipt["cold_start_ns"],
            corpus_states=len(observations), **receipt["summary"]))
    csv_write(folder / "summary.csv", summaries)
    result = dict(status="CURRENTLY_VERIFIED_PASS", methods=11, replicates=len(specs),
        state_count=len(observations), independent_performance_samples=False,
        identity_sha256=digest(identity), summaries=summaries)
    atomic_json(folder / "complete.json", result, immutable=True)
    return result


def run_deadline_selected(run_dir):
    """Prespecified DEV-only deadline diagnostic: first root,4clouds,5budgets.

    Use replicate1 for ALL11 methods, declared before observing this sweep.
    These220 planned missions describe one checkpoint per method. They do not
    estimate training variability and cannot be pooled with fixed-work test.
    """
    from .pipeline import ScenarioPool
    run = Path(run_dir).resolve()
    specs = [spec for spec in _selected_specs(run) if spec["rep"] == 1]
    pool = ScenarioPool(run, "dev")
    if not pool.entries:
        raise ValueError("No authorized development roots")
    entry = pool.entries[0]
    root = run / "profiling" / "deadline_dev"
    identity = dict(schema="first-dev-root-deadline-diagnostic-v1", selection_sha256=sha(run / "selection.json"),
        weather_root=entry["weather_root"], coverages=[20, 40, 60, 80], budgets_ms=list(BUDGETS_MS),
        methods=list(SELECTED_METHODS), replicate=1, planned_missions=220,
        runtime_sha256=sha(Path(__file__)), scope="development-only single-checkpoint diagnostic")
    atomic_json(root / "identity.json", identity, immutable=True)
    rows = []
    for coverage in (20, 40, 60, 80):
        tape, _ = pool.scenario(entry, coverage)
        for budget in BUDGETS_MS:
            for spec in specs:
                target = root / f"p{coverage}" / f"d{budget}ms" / spec["method"]
                cell = dict(split="development", weather_root=entry["weather_root"], coverage_pct=coverage,
                    method=spec["method"], rep=1, rep_id=spec["rep_id"], budget_ms=budget,
                    scenario_id=pool.scenario_id(entry, coverage), diagnostic_identity=digest(identity))
                cell_spec = dict(spec, rng_seed=derive_seed("deadline-dev", spec["method"], 1, entry["weather_root"], coverage))
                expected = dict(cell, policy_spec=cell_spec, budget_ms=budget)
                if (target / "receipt.json").exists():
                    if read(target / "identity.json") != expected:
                        raise ValueError("Deadline diagnostic resume identity changed")
                    receipt = read(target / "receipt.json")
                    for name, checksum in receipt.get("artifacts", {}).items():
                        if sha(target / name) != checksum:
                            raise ValueError("Deadline diagnostic artifact changed")
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    attempt_index = 1
                    while target.with_name(target.name + f".attempt{attempt_index}").exists():
                        attempt_index += 1
                    attempt = target.with_name(target.name + f".attempt{attempt_index}")
                    receipt = run_deadline_mission(attempt, cell, cell_spec, tape, budget)
                    os.replace(attempt, target)
                rows.append(dict(method=spec["method"], rep=1, coverage_pct=coverage, budget_ms=budget,
                    status=receipt["status"], completed_slots=receipt["completed_slots"],
                    mission_complete=receipt["mission_complete"], key_gbit=receipt["key_gbit"],
                    receipt_path=str((target / "receipt.json").relative_to(run)), **receipt["decision_summary"]))
                csv_write(root / "summary.csv", rows)
    result = dict(status="COMPLETE_DIAGNOSTIC", planned_missions=220, receipts=len(rows),
        full_missions=sum(bool(row["mission_complete"]) for row in rows),
        failed_or_no_response=sum(row["status"] != "ok" for row in rows),
        independent_evaluation=False, selected_rep=1)
    atomic_json(root / "complete.json", result, immutable=True)
    return result
