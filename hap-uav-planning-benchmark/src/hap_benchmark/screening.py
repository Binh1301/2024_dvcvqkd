"""Development-only fixed-work search screening and counterfactual proxy checks.

Timing screening is distinct from the >=100-call deployment warmup/profiling.
No evaluation outcomes or original/private weather are read. A screened config
is only a development candidate: complete paired dev missions still select the
single final configuration before the evaluation protocol can be sealed.
"""
from __future__ import annotations

from pathlib import Path
import json
import os
import pickle
import time

import numpy as np
from scipy.stats import spearmanr

from hap_uav_cvqkd.resources import config

from .environment import Environment, PolicyObservation, ReadOnlySnapshot, candidate_record
from .io import atomic_json, csv_write, derive_seed, digest, read, sha
from .policies import NativePolicy
from .scenario import load_tape
from .search import SearchPolicy, config_grid

COVERAGES = (20, 40, 60, 80)
SCREEN_DIR = Path("development/search_screening")
PROXY_DIR = Path("development/proxy_validation")
STATE_RECIPE = "coverage-round-robin-battery-85-50-15-and-rare-dense-v1"
METHODS = ("beam", "mcts", "cem")


def _inside(root, relative):
    root = Path(root).resolve()
    result = (root / relative).resolve()
    if not result.is_relative_to(root):
        raise ValueError("Development artifact escapes its run directory")
    return result


def _weather_path(run_dir, state):
    folder = _inside(Path(run_dir) / "weather", str(state["weather_root"]))
    receipt = read(folder / "scenario.json")
    relative = receipt["tapes"][str(state["coverage_pct"])]
    path = _inside(folder, relative)
    if sha(path) != receipt["files"][relative]:
        raise ValueError("Development weather identity changed")
    return path


def state_observation(run_dir, state, tape=None):
    """Reconstruct allowed history at a recorded decision boundary."""
    cfg = config()
    tape = load_tape(_weather_path(run_dir, state)) if tape is None else tape
    current = ReadOnlySnapshot(tape[int(state["slot"])], int(state["slot"]) * cfg.dt_s, cfg)
    if "current_mask_sha256" in state:
        import hashlib
        if hashlib.sha256(np.ascontiguousarray(current.mask).tobytes()).hexdigest() != state["current_mask_sha256"]:
            raise ValueError("Screen state current frame changed")
    return PolicyObservation(np.asarray(state["q"], float), float(state["remaining_j"]),
                             float(state["heading_rad"]), int(state["slot"]),
                             int(state["past_clear_slots"]), current, cfg)


def build_state_corpus(run_dir, dev_rows, max_states=16):
    """Deterministically cover cloud levels, battery stages and rare dense states.

    Selection never uses key yield or latency. For the first three passes,
    roots rotate across coverage and battery stage. A fourth pass prefers the
    missing dense/coarse branch within each coverage. Descriptor masks are
    hashed, while all future maps remain only in the environment/scenario code.
    """
    if not isinstance(max_states, int) or max_states < 1:
        raise ValueError("Positive state-corpus size required")
    run_dir = Path(run_dir)
    rows = [dict(r.get("row", r)) for r in dev_rows]
    rows = [r for r in rows if r.get("method") == "eaceg" and r.get("status") == "ok"]
    rows.sort(key=lambda r: (int(r["coverage_pct"]), str(r["weather_root"]), r["trajectory_path"]))
    if not rows:
        raise ValueError("No complete native EACEG development trajectory available")
    cfg = config()
    pool = {c: [] for c in COVERAGES}
    for row in rows:
        coverage = int(row["coverage_pct"])
        if coverage not in pool:
            raise ValueError("Unexpected development coverage")
        path = _inside(run_dir, row["trajectory_path"])
        checksum = sha(path)
        with np.load(path, allow_pickle=False) as source:
            arrays = {name: source[name] for name in source.files}
        K = len(arrays["q"]) - 1
        if not K:
            continue
        if len(arrays["remaining"]) != K + 1 or len(arrays["actual"]) != K + 1:
            raise ValueError("Inconsistent native development trajectory")
        headings = arrays.get("headings")
        if headings is None:
            # Reconstruct exactly the native heading update: hover preserves it.
            headings = [0.0]
            for movement in np.diff(arrays["q"], axis=0):
                headings.append(float(np.arctan2(movement[1], movement[0]))
                                if np.linalg.norm(movement) > 1e-10 else headings[-1])
            headings = np.asarray(headings)
        clear = np.r_[0, np.cumsum(arrays["actual"][1:] == 0)]
        dense = arrays.get("dense")
        candidates = []
        rho = arrays["remaining"][:-1] / cfg.energy_j
        for stage, target in enumerate((.85, .5, .15)):
            candidates.append((int(np.argmin(abs(rho - target))), stage, "battery"))
        if dense is not None:
            if len(dense) != K:
                raise ValueError("Dense decision flags do not match trajectory")
            for flag in (0, 1):
                eligible = np.flatnonzero(np.asarray(dense) == flag)
                if len(eligible):
                    slot = int(eligible[len(eligible) // 2])
                    stage = min(2, int((1 - rho[slot]) * 3))
                    candidates.append((slot, stage, "dense" if flag else "coarse"))
        for slot, stage, reason in candidates:
            state = dict(weather_root=str(row["weather_root"]), coverage_pct=coverage,
                scenario_id=str(row["scenario_id"]), trajectory_path=str(row["trajectory_path"]),
                trajectory_sha256=checksum, slot=slot, q=arrays["q"][slot].tolist(),
                remaining_j=float(arrays["remaining"][slot]), heading_rad=float(headings[slot]),
                past_clear_slots=int(clear[slot]), battery_stage=stage, selection_reason=reason,
                dense_hint=bool(dense[slot]) if dense is not None else None)
            state["state_id"] = digest({k: state[k] for k in
                ("weather_root", "coverage_pct", "trajectory_sha256", "slot")})[:24]
            pool[coverage].append(state)
    selected = []
    seen = set()

    def add(state):
        if state["state_id"] not in seen and len(selected) < max_states:
            seen.add(state["state_id"])
            selected.append(dict(state))

    for stage in range(3):
        for c_index, coverage in enumerate(COVERAGES):
            choices = [s for s in pool[coverage] if s["battery_stage"] == stage and s["selection_reason"] == "battery"]
            if choices:
                add(choices[(c_index + 4 * stage) % len(choices)])
    # Prefer each coverage's less represented generator branch, without outcome
    # selection. A final deterministic pass fills any leftover capacity.
    for coverage in COVERAGES:
        represented = {s["dense_hint"] for s in selected if s["coverage_pct"] == coverage}
        choices = sorted(pool[coverage], key=lambda s: (
            s["dense_hint"] in represented, s["selection_reason"] == "battery",
            s["weather_root"], s["slot"]))
        for state in choices:
            if state["state_id"] not in seen:
                add(state)
                break
    for coverage in COVERAGES:
        for state in pool[coverage]:
            add(state)
    import hashlib
    tapes = {}
    for state in selected:
        key = (state["weather_root"], state["coverage_pct"])
        if key not in tapes:
            tapes[key] = load_tape(_weather_path(run_dir, state))
        obs = state_observation(run_dir, state, tapes[key])
        record = candidate_record(obs)
        state.update(current_mask_sha256=hashlib.sha256(np.ascontiguousarray(obs.current.mask).tobytes()).hexdigest(),
                     dense=bool(record["dense_search_used"]), clear_available=bool(record["clear_feasible"].any()),
                     candidates=len(record["q"]), feasible=int(record["feasible"].sum()))
    return selected


def select_configs(summaries, regret_by_config=None, max_configs=4):
    """At most one candidate from each latency quartile, fixed before evaluation.

    With labels: lowest mean subset-regret, then P99, then config ID. Without
    labels: central rank in each sorted latency quartile, then config ID. This
    is explicitly provisional screening, not final yield-based dev selection.
    """
    if max_configs < 1:
        raise ValueError("At least one screened configuration is required")
    selected = {}
    for method in METHODS:
        rows = sorted([r for r in summaries if r["method"] == method and r["status"] == "ok"],
                      key=lambda r: (r["p99_ms"], r["config_id"]))
        if not rows:
            selected[method] = []
            continue
        chosen = []
        for chunk in np.array_split(np.arange(len(rows)), min(max_configs, len(rows))):
            group = [rows[int(i)] for i in chunk]
            if regret_by_config is not None:
                if any(r["config_id"] not in regret_by_config for r in group):
                    raise ValueError("Incomplete regret labels cannot silently change quartile selection")
                pick = min(group, key=lambda r: (regret_by_config[r["config_id"]], r["p99_ms"], r["config_id"]))
            else:
                pick = group[(len(group) - 1) // 2]
            chosen.append(dict(pick["config"]))
        selected[method] = chosen
    return selected


def screen(run_dir, dev_rows, train_statistics, max_states=16):
    """Run the full 40-point grid on a frozen development state corpus; resume.

    One timed fixed-work call per state/config is a diagnostic only; cold-start
    effects are retained here. Statistical runtime reporting uses a separate
    serial profiling stage with its prescribed warmup and replay passes.
    """
    run_dir = Path(run_dir)
    folder = run_dir / SCREEN_DIR
    states = build_state_corpus(run_dir, dev_rows, max_states)
    identity = dict(schema="search-fixed-work-screen-v1", state_recipe=STATE_RECIPE,
        states=states, train_statistics=train_statistics,
        producers={name: sha(Path(__file__).parent / name) for name in ("screening.py", "search.py", "environment.py")})
    atomic_json(folder / "state_corpus.json", identity, immutable=True)
    identity_hash = digest(identity)
    calls = []
    summaries = []
    for method in METHODS:
        for cfg in config_grid(method):
            config_id = digest({"method": method, "config": cfg})
            cfg_calls = []
            for state in states:
                call_id = digest([identity_hash, method, config_id, state["state_id"]])[:24]
                path = folder / "calls" / (call_id + ".json")
                if path.exists():
                    item = read(path)
                    if item["screen_id"] != identity_hash:
                        raise ValueError("Search screen resume identity changed")
                else:
                    obs = state_observation(run_dir, state)
                    policy = SearchPolicy(method, cfg, derive_seed("screen", method, config_id, state["state_id"]),
                                          train_statistics["ubar"], train_statistics["ebar"])
                    start = time.perf_counter_ns()
                    record = policy.act(obs)
                    action = record["selected"]
                    if action is None or not record["feasible"][action]:
                        raise ValueError("Screen planner returned no valid native action")
                    latency = time.perf_counter_ns() - start
                    item = dict(screen_id=identity_hash, state_id=state["state_id"], method=method,
                        config_id=config_id, config=cfg, latency_ns=latency, selected_action=int(action),
                        selected_q=record["q"][action].tolist(), metadata=record["search_metadata"], status="ok")
                    atomic_json(path, item, immutable=True)
                cfg_calls.append(item)
                calls.append(item)
            raw = np.asarray([r["latency_ns"] for r in cfg_calls], dtype=np.int64) / 1e6
            summaries.append(dict(method=method, config_id=config_id, config=cfg, status="ok",
                states=len(raw), mean_ms=float(np.mean(raw)), p99_ms=float(np.quantile(raw, .99)),
                max_ms=float(np.max(raw)), candidate_calls=sum(r["metadata"]["candidate_calls"] for r in cfg_calls),
                branches_generated=sum(r["metadata"]["branches_generated"] for r in cfg_calls)))
    selected = select_configs(summaries)
    receipt = dict(status="CURRENTLY_VERIFIED_PASS", screen_id=identity_hash, state_count=len(states),
        coverage_complete=set(s["coverage_pct"] for s in states) == set(COVERAGES),
        generator_branches=sorted(set(str(s["dense"]) for s in states)), states=states,
        summaries=summaries, selected=selected, calls=len(calls),
        selection_rule="four latency rank quartiles; central rank without regret labels",
        regret_labels_available=False, scientific_scope="DEVELOPMENT_FIXED_STATE_SCREEN_ONLY",
        final_config_selection_complete=False, runtime_warmup_applied=False)
    atomic_json(folder / "receipt.json", receipt, immutable=True)
    csv_write(folder / "summary.csv", [{**r, "config": json.dumps(r["config"], sort_keys=True)} for r in summaries])
    return receipt


def proxy_metrics(proxy, keys, selected_indices=(), tie_atol_gbit=1e-10):
    """Within-state correlation, top-1 tie accuracy and subset regret only."""
    proxy, keys = np.asarray(proxy, float), np.asarray(keys, float)
    if proxy.ndim != 1 or proxy.shape != keys.shape or not len(proxy) or not np.isfinite([proxy, keys]).all():
        raise ValueError("Finite, aligned proxy and independent full-mission labels required")
    best = float(keys.max())
    best_ids = np.flatnonzero(keys >= best - tie_atol_gbit)
    predicted = int(np.flatnonzero(proxy >= proxy.max() - 1e-10)[0])
    constant_keys = bool(np.ptp(keys) <= tie_atol_gbit)
    constant_proxy = bool(np.ptp(proxy) <= 1e-10)
    correlation = None if constant_keys or constant_proxy else float(spearmanr(proxy, keys).statistic)
    return dict(candidate_count=len(proxy), proxy_top1_index=predicted,
        top1_in_best_tie_group=bool(predicted in best_ids), top1_subset_regret_gbit=best-float(keys[predicted]),
        all_key_labels_tied=constant_keys, all_proxy_scores_tied=constant_proxy,
        spearman_within_state=correlation, best_tie_count=len(best_ids),
        selected_subset_regret_gbit=[best-float(keys[int(i)]) for i in selected_indices],
        scope="regret within prespecified candidate union, not a global optimum")


def _restore_prefix(environment, arrays, slot):
    state = environment.state_dict()
    for source, target in (("q", "qpath"), ("energy", "energy"), ("remaining", "remaining"),
                           ("headings", "headings"), ("actual", "actual")):
        state[target] = arrays[source][:slot+1].tolist()
    state["selected"] = arrays["selected"][:slot].tolist()
    environment.load_state_dict(state)


def _label_action(run_dir, state, tape, record, action, folder, identity):
    """Force one action, then EACEG to the true end; atomic local resume."""
    final_path = folder / "receipt.json"
    if final_path.exists():
        receipt = read(final_path)
        if receipt["identity"] != identity or sha(folder / "trajectory.npz") != receipt["trajectory_sha256"]:
            raise ValueError("Proxy-label resume identity/artifact mismatch")
        return receipt
    folder.mkdir(parents=True, exist_ok=True)
    environment = Environment(tape)
    checkpoint = folder / "checkpoint.pkl"
    if checkpoint.exists():
        # Only locally produced trusted checkpoints under this run are accepted.
        with checkpoint.open("rb") as stream:
            saved = pickle.load(stream)
        if saved["identity"] != identity:
            raise ValueError("Proxy-label checkpoint identity mismatch")
        environment.load_state_dict(saved["environment"])
    else:
        path = _inside(run_dir, state["trajectory_path"])
        if sha(path) != state["trajectory_sha256"]:
            raise ValueError("Development history changed before proxy continuation")
        with np.load(path, allow_pickle=False) as source:
            arrays = {name: source[name] for name in source.files}
        if "headings" not in arrays:
            raise ValueError("Counterfactual continuation requires stored exact native headings")
        _restore_prefix(environment, arrays, int(state["slot"]))
        environment.step(record, int(action))
    began = time.perf_counter()
    continuation = NativePolicy("eaceg")

    def save():
        temporary = checkpoint.with_suffix(".tmp")
        with temporary.open("wb") as stream:
            pickle.dump(dict(identity=identity, environment=environment.state_dict()), stream, protocol=5)
            stream.flush(); os.fsync(stream.fileno())
        os.replace(temporary, checkpoint)

    try:
        while not environment.done:
            r = continuation.act(environment.observation())
            environment.step(r, r["selected"])
            if environment.slot % 200 == 0:
                save()
    except BaseException:
        save()
        raise
    arrays = environment.arrays()
    temporary = folder / "trajectory.tmp.npz"
    np.savez_compressed(temporary, **arrays)
    os.replace(temporary, folder / "trajectory.npz")
    receipt = dict(identity=identity, status="ok", key_gbit=environment._finish_info()["key_gbit"],
        final_slots=environment.slot, violations=0, trajectory_sha256=sha(folder / "trajectory.npz"),
        elapsed_s=time.perf_counter()-began, continuation="native EACEG to true native termination")
    atomic_json(final_path, receipt, immutable=True)
    return receipt


def evaluate_proxy(run_dir, states, tape_provider, selected_configs, train_statistics,
                   *, quality_variant=None, random_actions=8):
    """Label the common dev-action union; labels never enter policy training.

    The controlled proxy check uses the common *one-step* clear/tail utility
    for every union action. Actual multi-step planner branch values are logged
    separately, not mixed into one rank correlation. An optional normalized
    mean-transmittance alternative must be explicitly predeclared with its
    positive training-only normalization before this function is invoked.
    """
    if random_actions != 8:
        raise ValueError("The prespecified proxy union includes eight random feasible draws")
    if not states:
        raise ValueError("At least one development state is required for proxy validation")
    if quality_variant is not None:
        if (quality_variant.get("name") != "normalized_mean_transmittance"
            or quality_variant.get("predeclared") is not True
            or not np.isfinite(quality_variant.get("train_reference", float("nan")))
            or quality_variant["train_reference"] <= 0):
            raise ValueError("Quality proxy requires an explicit predeclared training-only normalization")
    run_dir = Path(run_dir)
    folder = run_dir / PROXY_DIR
    if quality_variant is not None:
        folder = folder / "variants" / digest(quality_variant)[:16]
    identity = dict(schema="independent-dev-proxy-union-v1", states=states, selected_configs=selected_configs,
                    train_statistics=train_statistics, quality_variant=quality_variant,
                    source_sha256=sha(Path(__file__)), tie_atol_gbit=1e-10, random_feasible_actions=8,
                    common_proxy_horizon=1, no_development_labels_used_for_training=True)
    atomic_json(folder / "identity.json", identity, immutable=True)
    protocol_id = digest(identity)
    output = []
    for state in states:
        state_path = folder / "states" / (state["state_id"] + ".json")
        if state_path.exists():
            result = read(state_path)
            if result["protocol_id"] != protocol_id or result["state"] != state:
                raise ValueError("Proxy-state resume identity mismatch")
            for label in result["labels"]:
                label_folder = folder / "labels" / state["state_id"] / str(label["action"])
                saved = read(label_folder / "receipt.json")
                if (saved["identity"] != label["label_identity"]
                    or sha(label_folder / "trajectory.npz") != saved["trajectory_sha256"]):
                    raise ValueError("Completed proxy-state label artifact changed")
            output.append(result)
            continue
        tape = tape_provider(state) if tape_provider is not None else load_tape(_weather_path(run_dir, state))
        obs = state_observation(run_dir, state, tape)
        record = candidate_record(obs)
        physical = np.flatnonzero(record["feasible"])
        if not len(physical):
            raise ValueError("Proxy corpus contains an empty-action state")
        selected = []
        planner_rows = []
        for method in METHODS:
            for cfg in selected_configs.get(method, []):
                cfg_id = digest({"method": method, "config": cfg})
                planner = SearchPolicy(method, cfg, derive_seed("proxy-search", method, cfg_id, state["state_id"]),
                                       train_statistics["ubar"], train_statistics["ebar"])
                planned = planner.act(obs)
                action = int(planned["selected"])
                if not np.array_equal(planned["q"][action], record["q"][action]):
                    raise ValueError("Planner does not share the native action mapping")
                selected.append(action)
                planner_rows.append(dict(method=method, config_id=cfg_id, action=action,
                                         branch_metadata=planned["search_metadata"]))
        baseline = NativePolicy("eaceg").act(obs)
        baseline_action = int(baseline["selected"])
        if not np.array_equal(baseline["q"][baseline_action], record["q"][baseline_action]):
            raise ValueError("Native EACEG and benchmark candidate mapping differ")
        rng = np.random.default_rng(derive_seed("proxy-independent-union", state["state_id"]))
        random_ids = rng.choice(physical, size=min(8, len(physical)), replace=False).tolist()
        union = sorted(set(selected + [baseline_action] + list(map(int, random_ids))))
        common = SearchPolicy("beam", {"horizon": 1}, ubar=train_statistics["ubar"], ebar=train_statistics["ebar"])
        common.act(obs)  # Initializes the exact shared terminal/forecast checks.
        from .search import _Node
        root = _Node(obs.q, obs.remaining_j, obs.heading_rad, obs.slot)
        proxy = []
        keys = []
        labels = []
        for action in union:
            child = common._child(root, record, action)
            value = common.utility(child)
            quality_ns = 0
            if quality_variant is not None:
                from hap_uav_cvqkd.qkd.mission import exposure
                started = time.perf_counter_ns()
                q = record["q"][action]
                moments = exposure(np.vstack((q, q)), np.zeros(2, dtype=np.uint8))
                mean_t = float(moments[:, 2].sum() / moments[:, 0].sum())
                factor = mean_t / quality_variant["train_reference"]
                value += int(record["candidate_predicted_blockage"][action] == 0) * (factor - 1)
                quality_ns = time.perf_counter_ns() - started
            label_identity = dict(protocol_id=protocol_id, state_id=state["state_id"], action=action,
                                  q=record["q"][action].tolist(), scenario_id=state["scenario_id"])
            label = _label_action(run_dir, state, tape, record, action,
                                  folder / "labels" / state["state_id"] / str(action), label_identity)
            proxy.append(float(value)); keys.append(float(label["key_gbit"]))
            labels.append(dict(action=action, proxy=float(value), key_gbit=float(label["key_gbit"]),
                               quality_query_ns=quality_ns, label_identity=label_identity))
        metrics = proxy_metrics(proxy, keys, [union.index(j) for j in selected])
        for row in planner_rows:
            row["subset_regret_gbit"] = float(max(keys)-keys[union.index(row["action"])])
            row["top1_in_best_tie_group"] = bool(row["subset_regret_gbit"] <= 1e-10)
        result = dict(protocol_id=protocol_id, state=state, actions=union, random_actions=random_ids, baseline_action=baseline_action,
                      labels=labels, metrics=metrics, planners=planner_rows,
                      common_proxy="one-step clear-slot plus training-calibrated tail",
                      no_global_optimum_claim=True)
        atomic_json(state_path, result, immutable=True)
        output.append(result)
    correlations = [s["metrics"]["spearman_within_state"] for s in output
                    if s["metrics"]["spearman_within_state"] is not None]
    receipt = dict(status="CURRENTLY_VERIFIED_PASS", protocol_id=protocol_id, states=len(output),
        coverage_complete=set(s["state"]["coverage_pct"] for s in output) == set(COVERAGES),
        labeled_distinct_first_actions=sum(len(s["actions"]) for s in output),
        all_key_tie_states=sum(s["metrics"]["all_key_labels_tied"] for s in output),
        mean_within_state_spearman=float(np.mean(correlations)) if correlations else None,
        mean_one_step_subset_regret_gbit=float(np.mean([s["metrics"]["top1_subset_regret_gbit"] for s in output])),
        one_step_top1_best_tie_rate=float(np.mean([s["metrics"]["top1_in_best_tie_group"] for s in output])),
        scientific_scope="DEVELOPMENT_ONLY_SUBSET_PROXY_VALIDITY", quality_variant=quality_variant,
        multi_step_branch_values_logged_separately=True, used_for_training=False,
        receipt_path=str((folder / "receipt.json").relative_to(run_dir)),
        per_state_results=[str((folder / "states" / (s["state"]["state_id"] + ".json")).relative_to(run_dir)) for s in output])
    atomic_json(folder / "receipt.json", receipt, immutable=True)
    return receipt
