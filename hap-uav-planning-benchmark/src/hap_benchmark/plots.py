"""IEEE-sized figures drawn exclusively from saved, labelled observations."""
from __future__ import annotations

from array import array
from collections import defaultdict
import csv
import gzip
import json
import math
from pathlib import Path

import numpy as np

from .analysis import design_modules, read_trajectory, trajectory_path
from .io import atomic_json, read, sha

COLORS = {"ltr_v1": "#009E73", "eaceg": "#D55E00", "a2c": "#0072B2", "dqn": "#CC79A7", "ppo": "#E69F00",
          "d3qn": "#56B4E9", "beam": "#332288", "mcts": "#882255", "ranknet": "#999933", "cem": "#44AA99", "sac": "#AA4499"}
SHORT = {"ltr_v1": "LTR-EACEG V1", "eaceg": "EACEG", "a2c": "A2C", "dqn": "DQN", "ppo": "PPO",
         "d3qn": "D3QN", "beam": "Beam MPC", "mcts": "MCTS", "ranknet": "RankNet", "cem": "CEM-MPC", "sac": "Discrete SAC"}


def _csv(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def _finite(value):
    try:
        value = float(value)
        return value if math.isfinite(value) else None
    except (TypeError, ValueError):
        return None


def _source_rows(run, split):
    name = {"evaluation": "missions.csv", "dev": "dev_missions.csv", "smoke": "smoke_missions.csv"}.get(split)
    return _csv(run / name) if name else []


def plot(run_dir):
    """Return a ten-figure manifest; unsupported panels are explicitly NOT_RUN."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    matplotlib.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
                                "font.size": 8, "axes.labelsize": 8.5, "axes.titlesize": 8.5, "legend.fontsize": 8,
                                "xtick.labelsize": 8, "ytick.labelsize": 8, "pdf.fonttype": 42, "ps.fonttype": 42,
                                "figure.dpi": 120, "savefig.dpi": 600, "axes.linewidth": .65,
                                "lines.linewidth": 1.05, "grid.alpha": .25})
    run = Path(run_dir).resolve()
    dest = run / "figures"
    dest.mkdir(parents=True, exist_ok=True)
    analysis = run / "analysis"
    status_path = analysis / "status.json"
    status = read(status_path) if status_path.exists() else dict(scope="NOT_RUN", split="none", confirmatory=False)
    scope = status.get("scope", "NOT_RUN")
    split = status.get("split", "none")
    title_scope = "Locked evaluation" if status.get("confirmatory") else f"{split.upper()} · descriptive, partial"
    study, _ = design_modules()
    manifest = dict(scope=scope, actual_data_only=True, figures={}, limitations=["PE-limited estimates; no composable-security claim",
                                                                                 "Fixed-work misses do not measure yield under enforced deadlines"])
    source_hashes = {}
    def source(path):
        if path.exists():
            source_hashes[path.relative_to(run).as_posix()] = sha(path)
        return path
    def skip(number, name, reason):
        entry = dict(status="NOT_RUN", reason=reason)
        manifest["figures"][f"{number:02d}_{name}"] = entry
        atomic_json(dest / f"{number:02d}_{name}.status.json", entry)
    def save(number, name, fig, display_scope=None):
        shown_scope = display_scope or title_scope
        fig.suptitle(shown_scope, fontsize=8, y=.995)
        fig.tight_layout(rect=(0, 0, 1, .965), pad=.45)
        base = dest / f"{number:02d}_{name}"
        # No bbox_inches='tight': the exported page must remain 3.45 inches wide.
        fig.savefig(base.with_suffix(".pdf"), metadata={"Creator": "hap-uav-planning-benchmark", "Subject": shown_scope})
        fig.savefig(base.with_suffix(".png"), dpi=600)
        plt.close(fig)
        entry = dict(status="CURRENTLY_VERIFIED_PASS", pdf=base.with_suffix(".pdf").name, png=base.with_suffix(".png").name,
                     width_in=3.45, scope=display_scope or scope, sha256={suffix: sha(base.with_suffix("." + suffix)) for suffix in ("pdf", "png")})
        manifest["figures"][f"{number:02d}_{name}"] = entry
        atomic_json(base.with_suffix(".status.json"), entry)
    # A run can contain real training logs before it contains a mission table.
    # Conversely, stale derived tables cannot resurrect a NOT_RUN analysis.
    means = _csv(source(analysis / "means.csv")) if scope != "NOT_RUN" else []
    timing = _csv(source(analysis / "timing_summary.csv")) if scope != "NOT_RUN" else []
    metrics = _csv(source(analysis / "mission_metrics.csv")) if scope != "NOT_RUN" else []
    means = [x for x in means if _finite(x.get("mean_gbit")) is not None]
    # 1. The primary six are prespecified, never selected by the observed ranking.
    fig, ax = plt.subplots(figsize=(3.45, 2.55))
    drawn = 0
    for method in study.PROFILES["primary"]:
        points = sorted([x for x in means if x["method"] == method and x["coverage"] != "macro"], key=lambda x: int(x["coverage"]))
        if not points:
            continue
        xx, yy = [int(x["coverage"]) for x in points], [float(x["mean_gbit"]) for x in points]
        ax.plot(xx, yy, marker="o", ms=2.8, color=COLORS[method], label=SHORT[method])
        for x, y, row in zip(xx, yy, points):
            lo, hi = _finite(row.get("ci_lo")), _finite(row.get("ci_hi"))
            if lo is not None and hi is not None:
                ax.vlines(x, lo, hi, color=COLORS[method], lw=.75)
        drawn += 1
    if drawn:
        ax.set(xlabel="Target spatial cloud coverage (%)", ylabel="PE-limited key (Gbit/mission)", xticks=study.COVER)
        ax.grid(axis="y")
        ax.legend(ncol=2, handlelength=1.3, columnspacing=.8, frameon=False)
        save(1, "yield_coverage", fig)
    else:
        plt.close(fig)
        skip(1, "yield_coverage", "No primary-method mission observations")
    # 2. Quantiles are pooled calls from provided timing.py, not averaged P99s.
    pooled = {x["method"]: x for x in timing if x["coverage"] == "pooled" and _finite(x.get("p99_ms")) is not None}
    names = [a for a in study.PROFILES["extended"] if a in pooled]
    if names:
        fig, ax = plt.subplots(figsize=(3.45, max(2.5, .19 * len(names) + .9)))
        for i, method in enumerate(names):
            ax.scatter(float(pooled[method]["mean_ms"]), i, c=COLORS[method], marker="o", s=16)
            ax.scatter(float(pooled[method]["p99_ms"]), i, c=COLORS[method], marker="x", s=18)
        ax.scatter([], [], c="black", marker="o", s=16, label="Mean")
        ax.scatter([], [], c="black", marker="x", s=18, label="P99")
        ax.axvline(1000, color="black", ls="--", lw=.75, label="1 s")
        ax.set(xscale="log", xlabel="Online decision latency (ms)", yticks=range(len(names)), yticklabels=[SHORT[a] for a in names])
        ax.invert_yaxis()
        ax.grid(axis="x", which="major")
        ax.legend(frameon=False, ncol=3, loc="lower right", handlelength=1)
        save(2, "online_latency", fig)
    else:
        skip(2, "online_latency", "No verified complete per-slot timing logs")
    # 3. Actual macro means and actual pooled P99; Group B has triangle markers.
    pareto = _csv(source(analysis / "pareto.csv")) if scope != "NOT_RUN" else []
    if pareto:
        fig, ax = plt.subplots(figsize=(3.45, 2.6))
        for row in pareto:
            method = row["method"]
            ax.scatter(float(row["p99_ms"]), float(row["mean_gbit"]), c=COLORS.get(method, "black"),
                       marker="^" if row["family"] == "B" else "o", s=25, label=SHORT.get(method, method))
        # Connect only frontier points sharing the identical root cohort.
        cohorts = defaultdict(list)
        for row in pareto:
            if str(row.get("frontier")).lower() == "true":
                cohorts[row.get("root_ids", "")].append(row)
        for cohort in cohorts.values():
            points = sorted(cohort, key=lambda x: float(x["p99_ms"]))
            if len(points) > 1:
                ax.plot([float(x["p99_ms"]) for x in points], [float(x["mean_gbit"]) for x in points], ":", color=".4", zorder=0)
        ax.set(xscale="log", xlabel="Pooled P99 online latency (ms)", ylabel="Macro mean key (Gbit/mission)")
        ax.grid(axis="both")
        ax.legend(frameon=False, ncol=2, handlelength=.9, columnspacing=.6)
        save(3, "yield_latency", fig)
    else:
        skip(3, "yield_latency", "Balanced macro yield and verified pooled timing are not both available")
    # 4. Merely late fixed-work decisions are never turned into deadline yields.
    deadline_path = run / "deadline_missions.csv"
    if not deadline_path.exists():
        deadline_path = run / "profiling" / "deadline_dev" / "summary.csv"
    source(deadline_path)
    deadline = _csv(deadline_path)
    deadline_valid = []
    for row in deadline:
        if row.get("status") != "ok" or not row.get("receipt_path"):
            continue
        path = (run / row["receipt_path"]).resolve()
        if not path.is_relative_to(run) or not path.is_file():
            continue
        receipt = read(source(path))
        if receipt.get("mode") not in ("deadline_enforced", "enforced_deadline") and receipt.get("deadline_enforced") is not True:
            continue
        measured_split = row.get("split") or receipt.get("split") or receipt.get("identity", {}).get("split")
        if measured_split not in ("dev", "development") or receipt.get("status") != "ok" or receipt.get("mission_complete") is not True:
            continue
        artifacts = receipt.get("artifacts", {})
        if "trajectory.npz" not in artifacts:
            continue
        valid_artifacts = True
        for filename, checksum in artifacts.items():
            artifact = (path.parent / filename).resolve()
            if not artifact.is_relative_to(path.parent) or not artifact.is_file() or sha(artifact) != checksum:
                valid_artifacts = False
                break
        if not valid_artifacts:
            continue
        budget = _finite(row.get("deadline_ms", row.get("budget_ms")))
        key = _finite(row.get("key_gbit"))
        if budget is not None and budget > 0 and key is not None and key == _finite(receipt.get("key_gbit")):
            identity = receipt.get("identity", {})
            deadline_valid.append((row["method"], budget, key, str(identity.get("weather_root", "")),
                                   int(row.get("coverage_pct", identity.get("coverage_pct", -1)))))
    if deadline_valid:
        fig, ax = plt.subplots(figsize=(3.45, 2.5))
        grouped = defaultdict(dict)
        for method, budget, key, root, coverage in deadline_valid:
            grouped[method, budget, root][coverage] = key
        balanced = [(a, budget, float(np.mean(list(values.values()))))
                    for (a, budget, root), values in grouped.items() if root and set(values) == set(study.COVER)]
        for method in sorted({x[0] for x in balanced}):
            points = defaultdict(list)
            for a, budget, key in balanced:
                if a == method:
                    points[budget].append(key)
            xx = sorted(points)
            ax.plot(xx, [np.mean(points[x]) for x in xx], marker="o", ms=2.6, c=COLORS.get(method, "black"), label=SHORT.get(method, method))
        if balanced:
            ax.set(xscale="log", xlabel="Enforced deadline (ms)", ylabel="Macro key (Gbit/mission)")
            ax.legend(frameon=False, ncol=2)
            ax.grid(axis="y")
            save(4, "deadline_yield", fig, "DEV · complete deadline mission groups")
            manifest["figures"]["04_deadline_yield"].update(completed_missions=len(deadline_valid),
                                                            failed_or_incomplete_rows=len(deadline) - len(deadline_valid),
                                                            complete_root_budget_groups=len(balanced))
        else:
            plt.close(fig)
            skip(4, "deadline_yield", "Deadline receipts exist but no root-budget group completed all four coverages")
    else:
        skip(4, "deadline_yield", "No actual closed-loop deadline-enforced mission receipts; fixed-work timing is insufficient")
    # 5. No interpolation, synthetic learning curves, or assumed convergence.
    logs = sorted((run / "training").rglob("training_log.jsonl")) if (run / "training").exists() else []
    curves = []
    for path in logs:
        metadata_path = path.parent / "progress.json"
        metadata = read(metadata_path) if metadata_path.exists() else {}
        method = metadata.get("method", path.parent.name.split("_")[0])
        points = []
        for line in source(path).read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if row.get("event") == "episode" and _finite(row.get("key_gbit")) is not None:
                points.append((int(row["steps"]), float(row["key_gbit"])))
        if points:
            curves.append((method, points))
    if curves:
        fig, ax = plt.subplots(figsize=(3.45, 2.6))
        labelled = set()
        for method, points in curves:
            xx, yy = zip(*points)
            ax.plot(xx, yy, marker=".", ms=2.3, lw=.65, alpha=.65, c=COLORS.get(method, ".4"),
                    label=SHORT.get(method, method) if method not in labelled else None)
            labelled.add(method)
        ax.set(xlabel="Actual training interactions", ylabel="Completed train-mission key (Gbit)")
        ax.ticklabel_format(axis="x", style="sci", scilimits=(0, 0))
        ax.text(.01, .99, "All logged configurations; no convergence claim", transform=ax.transAxes, va="top", fontsize=8)
        ax.legend(frameon=False, ncol=2)
        ax.grid(axis="y")
        save(5, "learning_curves", fig, "TRAIN · actual completed episodes")
    else:
        skip(5, "learning_curves", "No completed-episode training logs yet")
    # 6. Offline calibration metrics are never labelled independent evaluation.
    rankers = []
    rank_roots = (run / "ranknet", run / "training" / "ranknet")
    candidates = sorted({p for root in rank_roots if root.exists() for p in root.rglob("receipt.json")})
    for path in candidates:
        receipt = read(source(path))
        actual, fixed = receipt.get("calibration_metrics", {}), receipt.get("frozen_XGBoost_calibration_metrics", {})
        if _finite(actual.get("B_linear_NDCG5")) is not None and _finite(fixed.get("B_linear_NDCG5")) is not None:
            rankers.append((receipt.get("seed", path.parent.name), actual, fixed))
    if rankers:
        fig, ax = plt.subplots(figsize=(3.45, 2.5))
        xgb = [float(x[2]["B_linear_NDCG5"]) for x in rankers]
        nn = [float(x[1]["B_linear_NDCG5"]) for x in rankers]
        ax.scatter([0] * len(xgb), xgb, c=COLORS["ltr_v1"], marker="o", s=20)
        ax.scatter([1] * len(nn), nn, c=COLORS["ranknet"], marker="o", s=20)
        ax.set(xticks=[0, 1], xticklabels=["Frozen XGBoost", "RankNet"], ylabel="B-label linear-gain NDCG@5")
        ax.text(.5, .02, "Calibration / model selection; not independent test", ha="center", va="bottom", transform=ax.transAxes, fontsize=8)
        ax.grid(axis="y")
        save(6, "ranker_ablation", fig, "CALIBRATION · model-selection data")
    else:
        skip(6, "ranker_ablation", "No actual paired ranker metric receipts")
    # 7. Each point averages actual observations, with missingness kept explicit.
    if metrics:
        common = _csv(source(analysis / "common_duration_summary.csv"))
        common = [x for x in common if x.get("metric") in ("delta_common_gbit", "delta_full_gbit") and _finite(x.get("mean_gbit")) is not None]
        panels = 4 if common else 3
        fig, axes = plt.subplots(panels, 1, figsize=(3.45, 1.05 * panels + 1), sharex=True)
        methods = [a for a in study.PROFILES["extended"] if any(x["method"] == a for x in metrics)]
        for axis, field, label in zip(axes[:3], ("energy_j", "experienced_blockage", "clear_s"), ("Energy (kJ)", "Experienced blockage", "Clear time (s)")):
            for i, method in enumerate(methods):
                group = defaultdict(list)
                for row in metrics:
                    value = _finite(row.get(field))
                    if row["method"] == method and value is not None:
                        group[row["env_index"], row["coverage_pct"]].append(value)
                if group:
                    # Equal observed scenario weight; full-cohort summaries are in CSV.
                    value = float(np.mean([np.mean(x) for x in group.values()]))
                    axis.scatter(i, value / 1000 if field == "energy_j" else value, c=COLORS[method], s=17)
            axis.set_ylabel(label)
            axis.grid(axis="y")
        if common:
            for i, method in enumerate(methods):
                for marker, metric in (("o", "delta_common_gbit"), ("x", "delta_full_gbit")):
                    rr = [x for x in common if x["comparator"] == method and x["metric"] == metric]
                    if rr:
                        axes[3].scatter(i, float(rr[0]["mean_gbit"]), marker=marker, c=COLORS[method], s=18)
            axes[3].axhline(0, lw=.65, c=".4")
            axes[3].set_ylabel("V1 − method (Gbit)")
            axes[3].scatter([], [], c="black", marker="o", label="Common duration")
            axes[3].scatter([], [], c="black", marker="x", label="Full duration")
            axes[3].legend(frameon=False, fontsize=8)
        axes[-1].set(xticks=range(len(methods)), xticklabels=[SHORT[a] for a in methods])
        axes[-1].tick_params(axis="x", rotation=65)
        save(7, "mission_diagnostics", fig)
    else:
        skip(7, "mission_diagnostics", "No completed mission diagnostics")
    # 8. Fixed rule: smallest available env_index, coverage closest to 40%, then ID.
    missions = [x for x in metrics if x.get("status") == "ok" and x.get("method") in ("ltr_v1", "eaceg")]
    missions.sort(key=lambda x: (int(x["env_index"]), abs(int(x["coverage_pct"]) - 40), int(x["coverage_pct"]), x["method"]))
    chosen = []
    if missions:
        pair = (missions[0]["env_index"], missions[0]["coverage_pct"])
        for row in missions:
            if (row["env_index"], row["coverage_pct"]) != pair:
                continue
            try:
                path = trajectory_path(run, row, split)
                receipt = read(path.parent / "receipt.json")
                if receipt.get("status") != "ok" or receipt.get("artifacts", {}).get(path.name) != sha(path):
                    continue
                q, actual, mask = read_trajectory(source(path))
                chosen.append((row, q, actual, mask))
            except (OSError, KeyError, ValueError):
                continue
    if chosen:
        fig, ax = plt.subplots(figsize=(3.45, 3.05))
        initial_mask = next((x[3] for x in chosen if x[3] is not None), None)
        from hap_uav_cvqkd.resources import config
        cfg = config()
        side_km = cfg.side_m / 1000
        if initial_mask is not None:
            # Display the cloud-screen cells projected onto UAV coordinates,
            # using the exact inverse of the native affine ray intersection.
            fraction = (cfg.cloud_screen_altitude_m - cfg.uav_altitude_m) / (cfg.hap_altitude_m - cfg.uav_altitude_m)
            center = np.asarray(cfg.center_xy)
            lower = (np.zeros(2) - fraction * center) / (1 - fraction) / 1000
            upper = (np.full(2, cfg.side_m) - fraction * center) / (1 - fraction) / 1000
            ax.imshow(initial_mask, origin="lower", extent=(lower[0], upper[0], lower[1], upper[1]),
                      cmap="Greys", alpha=.35, vmin=0, vmax=1, interpolation="nearest")
        for row, q, _, _ in chosen:
            a = row["method"]
            ax.plot(q[:, 0] / 1000, q[:, 1] / 1000, c=COLORS[a], label=SHORT[a])
            ax.scatter(q[0, 0] / 1000, q[0, 1] / 1000, c=COLORS[a], marker="s", s=15)
            ax.scatter(q[-1, 0] / 1000, q[-1, 1] / 1000, c=COLORS[a], marker="x", s=20)
        ax.set(xlabel="UAV x (km)", ylabel="UAV y (km)", xlim=(0, side_km), ylim=(0, side_km), aspect="equal")
        note = "Projected initial cloud snapshot, t=0 s" if initial_mask is not None else "Saved trajectories; cloud snapshot unavailable"
        ax.set_title(f"Root index {pair[0]}, target {pair[1]}%\n{note}", fontsize=8)
        ax.legend(frameon=False, loc="best")
        save(8, "trajectory", fig)
        manifest["figures"]["08_trajectory"]["selection_rule"] = "smallest_env_index_then_closest_target_to_40_then_coverage"
    else:
        skip(8, "trajectory", "No saved baseline trajectory arrays")
    # 9. Difference units are V1 minus comparator; no slot pseudoreplication.
    differences = _csv(source(analysis / "root_differences.csv")) if scope != "NOT_RUN" else []
    differences = [x for x in differences if x["reference"] == "ltr_v1"]
    if differences:
        fig, ax = plt.subplots(figsize=(3.45, 2.65))
        for method in [a for a in study.PROFILES["extended"] if a != "ltr_v1"]:
            rr = sorted([x for x in differences if x["comparator"] == method], key=lambda x: int(x["env_index"]))
            if rr:
                ax.plot([int(x["env_index"]) for x in rr], [float(x["delta_gbit"]) for x in rr], marker=".", ms=3,
                        c=COLORS[method], label=SHORT[method])
        ax.axhline(0, c="black", lw=.7)
        ax.set(xlabel="Weather-root index", ylabel="V1 − method macro key (Gbit)")
        ax.legend(frameon=False, ncol=2, handlelength=1.1)
        ax.grid(axis="y")
        save(9, "root_differences", fig)
    else:
        skip(9, "root_differences", "No matched roots with four coverage levels and complete replicate panels")
    # 10. ECDF retains every verified production call; zero latencies stay zero.
    timing_file = status.get("timing_source") or {"evaluation": "decisions.csv.gz", "dev": "dev_decisions.csv.gz", "smoke": "smoke_decisions.csv.gz"}.get(split)
    path = run / timing_file if timing_file else None
    if path is not None and not path.exists() and path.with_suffix("").exists():
        path = path.with_suffix("")
    raw = defaultdict(lambda: array("q"))
    timing_status_path = analysis / "timing_status.json"
    timing_valid = timing_status_path.exists() and read(timing_status_path).get("status") == "CURRENTLY_VERIFIED_PASS"
    accepted = {tuple(x[k] for k in study.KEY) for x in metrics}
    if path is not None and path.exists() and timing_valid:
        opener = gzip.open if path.suffix == ".gz" else open
        with opener(source(path), "rt", encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                if tuple(row[k] for k in study.KEY) in accepted and row.get("mode") == "fixed_work":
                    raw[row["method"]].append(int(row["latency_ns"]))
    if any(len(x) for x in raw.values()):
        fig, ax = plt.subplots(figsize=(3.45, 2.65))
        for method in study.PROFILES["extended"]:
            if not len(raw[method]):
                continue
            values = np.sort(np.frombuffer(raw[method], dtype=np.int64)) / 1e6
            ax.step(values, np.arange(1, len(values) + 1) / len(values), where="post", c=COLORS[method], label=SHORT[method])
        ax.set(xscale="symlog", xlabel="Online latency (ms; linear near zero)", ylabel="Empirical cumulative fraction", ylim=(0, 1.01))
        ax.legend(frameon=False, ncol=2, handlelength=1.1)
        ax.grid(axis="both")
        save(10, "latency_ecdf", fig)
    else:
        skip(10, "latency_ecdf", "Verified raw per-call latency unavailable")
    manifest["source_hashes"] = source_hashes
    atomic_json(dest / "manifest.json", manifest)
    return manifest


# Both the verb and module-name spelling are convenient for orchestration.
plots = plot
