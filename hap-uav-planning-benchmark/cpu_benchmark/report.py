"""Saved-data analysis and seven IEEE figures for the CPU-only 400-mission panel.

Weather roots, carrying all four coverage levels, are the sampling units.
Controlled serial profiling is kept separate from contended mission timing.
This module never imports neural code or accesses historical held-out data.
"""
from __future__ import annotations
from collections import defaultdict
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import numpy as np

METHODS = ("eaceg", "ltr_v1", "beam", "mcts", "cem")
COVERAGES = (20, 40, 60, 80)
LABELS = dict(zip(METHODS, ("EACEG", "LTR-EACEG V1", "Beam MPC", "MCTS", "CEM-MPC")))
COLORS = dict(zip(METHODS, ("#D55E00", "#009E73", "#0072B2", "#CC79A7", "#7B6B47")))
MARKERS = dict(zip(METHODS, ("s", "o", "^", "D", "v")))
METRICS = ("key_gbit", "blockage_ratio", "clear_s", "duration_s", "energy_j", "key_per_joule_bits", "key_per_second_bits", "usable_expected_symbols", "peak_rss_bytes")
TIMING = ("mean_ms", "median_ms", "p95_ms", "p99_ms", "max_ms", "miss_1s", "peak_rss_bytes")
BOOTSTRAPS, BOOTSTRAP_SEED = 10_000, 817303


def _sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _clean(value):
    if isinstance(value, np.generic): value = value.item()
    if isinstance(value, float) and not math.isfinite(value): return None
    if isinstance(value, Path): return str(value)
    if isinstance(value, dict): return {str(k): _clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)): return [_clean(v) for v in value]
    return value


def _json(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(_clean(value), ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    os.replace(temp, path)


def _csv(path, rows):
    if not rows: return
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with Path(path).open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader(); writer.writerows(_clean(rows))


def _stats(values, draws=BOOTSTRAPS):
    values = np.asarray(values, float); values = values[np.isfinite(values)]; n = len(values)
    result = dict(n_roots=n, mean=float(values.mean()) if n else None, sd=float(values.std(ddof=1)) if n > 1 else None, ci_low=None, ci_high=None)
    if n > 1:
        # The identical root resampling indices are shared across complete
        # method/coverage/metric vectors, preserving paired environmental noise.
        idx = np.random.default_rng(BOOTSTRAP_SEED).integers(0, n, size=(draws, n))
        result["ci_low"], result["ci_high"] = map(float, np.quantile(values[idx].mean(axis=1), [.025, .975]))
    return result


def _latency(raw):
    raw = np.asarray(raw, np.int64)
    if raw.ndim != 1 or np.any(raw < 0): raise ValueError("Invalid raw latency nanoseconds")
    if not len(raw): return dict(calls=0, **{k: None for k in TIMING[:-1]}, miss_1s_count=0)
    med, p95, p99, maximum = np.quantile(raw, [.5, .95, .99, 1]) / 1e6
    misses = int(np.sum(raw > 1_000_000_000))
    return dict(calls=len(raw), mean_ms=float(raw.mean()) / 1e6, median_ms=float(med), p95_ms=float(p95), p99_ms=float(p99), max_ms=float(maximum), miss_1s=misses / len(raw), miss_1s_count=misses)


def _normalize(rows):
    result, seen, scenarios = [], set(), {}
    for source in rows:
        row = dict(source); method, env, cov = row["method"], int(row["env_index"]), int(row["coverage_pct"])
        if method not in METHODS or cov not in COVERAGES or not 1 <= env <= 20: raise ValueError("Unknown CPU mission cell")
        if (env, cov, method) in seen: raise ValueError("Duplicate CPU mission cell")
        seen.add((env, cov, method))
        if row.get("status", "ok") != "ok" or int(row.get("violations", 0)): raise ValueError("Failed/invalid missions belong in the failure ledger")
        row.update(env_index=env, coverage_pct=cov)
        for key in ("key_gbit", "energy_j", "duration_s", "clear_s"):
            row[key] = float(row[key])
            if not math.isfinite(row[key]) or row[key] < 0: raise ValueError("Invalid mission metric")
        if row["clear_s"] > row["duration_s"] + 1e-9: raise ValueError("Clear time exceeds duration")
        if row["clear_s"] == 0 and row["key_gbit"] != 0: raise ValueError("Key without clear transmission")
        duration, energy = row["duration_s"], row["energy_j"]
        blockage = 1 - row["clear_s"] / duration if duration else None
        if duration and row.get("blockage_ratio") is not None and abs(float(row["blockage_ratio"]) - blockage) > 1e-9: raise ValueError("Cloud accounting inconsistent")
        row.update(blockage_ratio=blockage, key_per_joule_bits=row["key_gbit"] * 1e9 / energy if energy else None,
                   key_per_second_bits=row["key_gbit"] * 1e9 / duration if duration else None, usable_expected_symbols=row["clear_s"] * 1e8)
        if row.get("scenario_id") and scenarios.setdefault((env, cov), row["scenario_id"]) != row["scenario_id"]: raise ValueError("Unmatched paired scenario")
        result.append(row)
    return sorted(result, key=lambda r: (r["env_index"], r["coverage_pct"], METHODS.index(r["method"])))


def analyze_rows(rows, *, draws=BOOTSTRAPS):
    rows = _normalize(rows); roots = sorted({r["env_index"] for r in rows})
    lookup = {(r["env_index"], r["coverage_pct"], r["method"]): r for r in rows}; summary, paired, paired_roots = [], [], []
    for method in METHODS:
        for cov in (*COVERAGES, "macro"):
            covers = COVERAGES if cov == "macro" else (cov,)
            eligible = [e for e in roots if all((e, c, method) in lookup for c in covers)]
            for metric in METRICS:
                values, used = [], []
                for root in eligible:
                    items = [lookup[root, c, method].get(metric) for c in covers]
                    if all(v is not None and math.isfinite(float(v)) for v in items): values.append(float(np.mean(items))); used.append(root)
                summary.append(dict(method=method, coverage=cov, metric=metric, mode="mission_root_mean", roots=";".join(map(str, used)), **_stats(values, draws)))
    for comparator in ("eaceg", "beam", "mcts", "cem"):
        for cov in (*COVERAGES, "macro"):
            covers = COVERAGES if cov == "macro" else (cov,)
            eligible = [e for e in roots if all((e, c, a) in lookup for c in covers for a in ("ltr_v1", comparator))]
            diffs, reference, others = [], [], []
            for root in eligible:
                ref = float(np.mean([lookup[root, c, "ltr_v1"]["key_gbit"] for c in covers])); other = float(np.mean([lookup[root, c, comparator]["key_gbit"] for c in covers]))
                reference.append(ref); others.append(other); diffs.append(ref - other)
                paired_roots.append(dict(env_index=root, coverage=cov, reference="ltr_v1", comparator=comparator, reference_gbit=ref, comparator_gbit=other, delta_gbit=ref - other))
            stats = _stats(diffs, draws); denominator = float(np.mean(others)) if others else 0
            paired.append(dict(reference="ltr_v1", comparator=comparator, coverage=cov, delta_direction="V1 minus comparator", **stats,
                               relative_pct=100 * stats["mean"] / denominator if denominator > 0 else None,
                               reference_mean_gbit=float(np.mean(reference)) if reference else None, comparator_mean_gbit=float(np.mean(others)) if others else None,
                               wins=int(np.sum(np.asarray(diffs) > 0)), ties=int(np.sum(np.asarray(diffs) == 0)), losses=int(np.sum(np.asarray(diffs) < 0)), roots=";".join(map(str, eligible))))
    return dict(status="complete" if len(rows) == 400 and len(roots) == 20 else "partial", missions=len(rows), missing_missions=400 - len(rows), roots=roots, metric_summary=summary, paired=paired, paired_roots=paired_roots, rows=rows)


def _profile_raw(profile):
    path = Path(profile["raw_path"])
    if not path.is_absolute(): raise ValueError("Profile raw_path must be absolute")
    with path.open(encoding="utf-8-sig", newline="") as stream: rows = list(csv.DictReader(stream))
    raw = np.array([int(row["latency_ns"]) for row in rows], np.int64)
    if "sample_count" in profile and int(profile["sample_count"]) != len(raw): raise ValueError("Profiling sample count mismatch")
    _latency(raw)
    return raw


def controlled_latency(profiles, *, draws=BOOTSTRAPS):
    groups, seen = defaultdict(dict), set()
    for profile in profiles:
        e, c, m = int(profile["env_index"]), int(profile["coverage_pct"]), profile["method"]
        if m not in METHODS or c not in COVERAGES or not 1 <= e <= 20 or (e, c, m) in seen: raise ValueError("Unknown or duplicate profiling cell")
        seen.add((e, c, m)); groups[m][e, c] = profile, _profile_raw(profile)
    pooled, root_summary = [], []
    for method in METHODS:
        for cov in (*COVERAGES, "macro"):
            covers = COVERAGES if cov == "macro" else (cov,)
            roots = sorted({e for e, c in groups[method] if all((e, k) in groups[method] for k in covers)})
            parts, root_stats = [], []
            for root in roots:
                raw = np.concatenate([groups[method][root, c][1] for c in covers]); item = _latency(raw)
                memory = [groups[method][root, c][0].get("peak_rss_bytes") for c in covers]
                item["peak_rss_bytes"] = max((float(m) for m in memory if m is not None), default=None)
                root_stats.append(item); parts.append(raw)
            if not parts: continue
            row = dict(method=method, coverage=cov, n_roots=len(roots), roots=";".join(map(str, roots)), mode="controlled_serial_pooled_calls", **_latency(np.concatenate(parts)), mean_ci_low=None, mean_ci_high=None, p99_ci_low=None, p99_ci_high=None)
            row["peak_rss_bytes"] = max((r["peak_rss_bytes"] for r in root_stats if r["peak_rss_bytes"] is not None), default=None)
            if len(roots) > 1:
                idx = np.random.default_rng(BOOTSTRAP_SEED).integers(0, len(roots), size=(draws, len(roots))); means, p99 = [], []
                if len({len(p) for p in parts}) == 1:
                    matrix = np.stack(parts)
                    for start in range(0, draws, 100):
                        sample = matrix[idx[start:start + 100]].reshape(-1, len(roots) * len(parts[0]))
                        means.extend(sample.mean(axis=1) / 1e6); p99.extend(np.quantile(sample, .99, axis=1) / 1e6)
                else:
                    for index in idx:
                        sample = np.concatenate([parts[int(i)] for i in index]); means.append(float(sample.mean()) / 1e6); p99.append(float(np.quantile(sample, .99)) / 1e6)
                row["mean_ci_low"], row["mean_ci_high"] = map(float, np.quantile(means, [.025, .975])); row["p99_ci_low"], row["p99_ci_high"] = map(float, np.quantile(p99, [.025, .975]))
            pooled.append(row)
            for metric in TIMING: root_summary.append(dict(method=method, coverage=cov, metric=metric, mode="controlled_serial_root_summary", **_stats([r[metric] for r in root_stats if r[metric] is not None], draws)))
    return pooled, root_summary


def pareto_points(summary, latency):
    points = []
    for method in METHODS:
        key = next((r for r in summary if r["method"] == method and r["coverage"] == "macro" and r["metric"] == "key_gbit"), None)
        cost = next((r for r in latency if r["method"] == method and r["coverage"] == "macro"), None)
        if key and cost and key["mean"] is not None and cost["p99_ms"] is not None: points.append(dict(method=method, key_gbit=key["mean"], p99_ms=cost["p99_ms"], pareto=True))
    for point in points:
        point["pareto"] = not any(p["key_gbit"] >= point["key_gbit"] and p["p99_ms"] <= point["p99_ms"] and (p["key_gbit"] > point["key_gbit"] or p["p99_ms"] < point["p99_ms"]) for p in points)
    return points


def _figures(folder, data, latency, points):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.colors import ListedColormap
    plt.rcParams.update({"font.family": "serif", "font.serif": ["DejaVu Serif"], "font.size": 8,
                         "axes.labelsize": 8, "legend.fontsize": 6.5, "xtick.labelsize": 7, "ytick.labelsize": 7,
                         "pdf.fonttype": 42, "ps.fonttype": 42, "axes.linewidth": .65, "lines.linewidth": 1.0})
    folder.mkdir(); figures = []

    def save(fig, name, description):
        if data["status"] != "complete": fig.text(.98, .995, f"Partial panel: {len(data['roots'])} roots", ha="right", va="top", fontsize=6)
        # Do not use bbox_inches=tight: preserve exactly 3.45-inch page width.
        fig.savefig(folder / (name + ".pdf"), metadata={"Title": description})
        fig.savefig(folder / (name + ".png"), dpi=600)
        figures.append(dict(name=name, description=description, width_in=3.45, height_in=float(fig.get_size_inches()[1]), pdf=name + ".pdf", png=name + ".png")); plt.close(fig)

    def curves(ax, metric, scale=1):
        for method in METHODS:
            valid = [(c, next((r for r in data["metric_summary"] if r["method"] == method and r["coverage"] == c and r["metric"] == metric), None)) for c in COVERAGES]
            valid = [(c, r) for c, r in valid if r and r["mean"] is not None]
            if not valid: continue
            x = [c for c, r in valid]; y = np.array([r["mean"] for c, r in valid]) * scale
            ax.plot(x, y, color=COLORS[method], marker=MARKERS[method], markersize=3.5, label=LABELS[method])
            if all(r["ci_low"] is not None for c, r in valid): ax.fill_between(x, np.array([r["ci_low"] for c, r in valid]) * scale, np.array([r["ci_high"] for c, r in valid]) * scale, color=COLORS[method], alpha=.10, linewidth=0)
        ax.set_xticks(COVERAGES); ax.grid(alpha=.2, linewidth=.5); ax.set_xlabel("Target cloud coverage (%)")

    fig, ax = plt.subplots(figsize=(3.45, 3.02)); curves(ax, "key_gbit")
    ax.set_ylabel("Key estimate (Gbit/mission)"); ax.legend(loc="upper center", bbox_to_anchor=(.5, -.25), ncol=3, frameon=False)
    fig.subplots_adjust(left=.18, right=.98, bottom=.30, top=.95)
    save(fig, "figure01_key_yield", "Mean mission key estimate and 95% weather-root pointwise confidence intervals")

    macro = {r["method"]: r for r in latency if r["coverage"] == "macro"}
    if macro:
        fig, ax = plt.subplots(figsize=(3.45, 2.8)); methods = [m for m in METHODS if m in macro]
        for i, method in enumerate(methods):
            for field, shift, marker in (("mean_ms", -.13, "o"), ("p99_ms", .13, "D")):
                value = macro[method][field]
                if value is not None: ax.scatter(value, i + shift, edgecolors=COLORS[method], facecolors=COLORS[method] if marker == "o" else "none", marker=marker, s=22)
        ax.axvline(1000, color=".35", ls="--", lw=.7, label="1 s")
        ax.scatter([], [], color=".2", marker="o", s=18, label="Mean"); ax.scatter([], [], edgecolor=".2", facecolor="none", marker="D", s=18, label="P99")
        if all(macro[m]["mean_ms"] > 0 and macro[m]["p99_ms"] > 0 for m in methods): ax.set_xscale("log")
        ax.set_yticks(range(len(methods)), [LABELS[m] for m in methods]); ax.invert_yaxis(); ax.set_xlabel("Controlled serial decision latency (ms)"); ax.grid(axis="x", alpha=.2)
        ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.01), ncol=3, frameon=False); fig.subplots_adjust(left=.33, right=.97, bottom=.20, top=.84)
        save(fig, "figure02_latency", "Controlled serial mean and pooled P99; contended mission timing is excluded")
    if points:
        fig, ax = plt.subplots(figsize=(3.45, 2.75))
        for point in points:
            method = point["method"]
            ax.scatter(point["p99_ms"], point["key_gbit"], color=COLORS[method], marker=MARKERS[method], s=32, label=LABELS[method], edgecolors="black" if point["pareto"] else COLORS[method], linewidths=.6)
        frontier = sorted((p for p in points if p["pareto"]), key=lambda p: p["p99_ms"])
        ax.plot([p["p99_ms"] for p in frontier], [p["key_gbit"] for p in frontier], "--", color=".4", lw=.7)
        if all(p["p99_ms"] > 0 for p in points): ax.set_xscale("log")
        ax.set_xlabel("Controlled serial P99 (ms)"); ax.set_ylabel("Macro-mean key estimate (Gbit)"); ax.grid(alpha=.2)
        ax.legend(loc="upper center", bbox_to_anchor=(.5, -.24), ncol=3, frameon=False); fig.subplots_adjust(left=.17, right=.98, bottom=.31, top=.95)
        save(fig, "figure03_pareto", "Sample Pareto frontier; outlined points maximize yield and minimize controlled serial P99")

    fig, ax = plt.subplots(figsize=(3.45, 3.02)); curves(ax, "blockage_ratio", 100); ax.set_ylabel("Experienced cloud blockage (%)")
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.25), ncol=3, frameon=False); fig.subplots_adjust(left=.17, right=.98, bottom=.30, top=.95)
    save(fig, "figure04_blockage", "Actual trajectory blockage and 95% weather-root pointwise confidence intervals")
    fig, axes = plt.subplots(2, 1, figsize=(3.45, 4.0), sharex=True)
    curves(axes[0], "duration_s"); axes[0].set_ylabel("Mission duration (s)"); axes[0].set_xlabel("")
    curves(axes[1], "energy_j", .001); axes[1].set_ylabel("Propulsion energy (kJ)")
    axes[1].legend(loc="upper center", bbox_to_anchor=(.5, -.25), ncol=3, frameon=False); fig.subplots_adjust(left=.19, right=.98, bottom=.22, top=.96, hspace=.18)
    save(fig, "figure05_duration_energy", "Native mission duration and propulsion energy with 95% weather-root confidence intervals")

    selected = [r for r in data["rows"] if r["env_index"] == 1 and r["coverage_pct"] == 60]
    if selected:
        from hap_uav_cvqkd.resources import config
        cfg = config(); tape = np.load(Path(selected[0]["tape_path"]), mmap_mode="r", allow_pickle=False)
        slots = np.linspace(0, max(r["duration_s"] for r in selected), 4).astype(int)[1:]
        fraction = (cfg.cloud_screen_altitude_m - cfg.uav_altitude_m) / (cfg.hap_altitude_m - cfg.uav_altitude_m)
        # Invert the native affine ray projection exactly. Do not resample or
        # interpolate binary cloud labels onto a new UAV raster.
        edge_x = (np.linspace(0, cfg.side_m, tape.shape[2] + 1) - fraction * cfg.center_xy[0]) / (1 - fraction) / 1000
        edge_y = (np.linspace(0, cfg.side_m, tape.shape[1] + 1) - fraction * cfg.center_xy[1]) / (1 - fraction) / 1000
        fig, axes = plt.subplots(3, 1, figsize=(3.45, 6.1))
        for ax, slot in zip(axes, slots, strict=True):
            ax.pcolormesh(edge_x, edge_y, tape[slot], cmap=ListedColormap(["white", "#C8CDD0"]), vmin=0, vmax=1, shading="flat", rasterized=False, linewidth=0)
            for row in selected:
                with np.load(Path(row["trajectory_path"]), allow_pickle=False) as source: q = source["q"][:min(slot + 1, len(source["q"]))]
                method = row["method"]; ax.plot(q[:, 0] / 1000, q[:, 1] / 1000, color=COLORS[method], label=LABELS[method], lw=1)
                ax.scatter(q[-1, 0] / 1000, q[-1, 1] / 1000, color=COLORS[method], marker=MARKERS[method], s=13)
            ax.set(xlim=(0, cfg.side_m / 1000), ylim=(0, cfg.side_m / 1000), ylabel="y (km)")
            ax.set_aspect("equal", adjustable="box"); ax.set_title(f"Observed cloud at {slot * cfg.dt_s:g} s", fontsize=8)
        axes[-1].set_xlabel("x (km)"); handles, labels = axes[-1].get_legend_handles_labels()
        fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .005), ncol=3, frameon=False)
        fig.subplots_adjust(left=.14, right=.98, top=.95, bottom=.10, hspace=.44)
        save(fig, "figure06_dynamic_trajectories", "Preselected root 1, 60% coverage; actual projected cloud snapshots and paths through min(t,K)")
    paired = [r for r in data["paired_roots"] if r["coverage"] == "macro"]
    if paired:
        fig, ax = plt.subplots(figsize=(3.45, 2.75))
        for offset, method in zip((-.18, -.06, .06, .18), ("eaceg", "beam", "mcts", "cem"), strict=True):
            group = [r for r in paired if r["comparator"] == method]
            ax.scatter([r["env_index"] + offset for r in group], [r["delta_gbit"] for r in group], color=COLORS[method], marker=MARKERS[method], s=18, label=LABELS[method])
        ax.axhline(0, color=".3", ls="--", lw=.7); ax.set_xlabel("Weather-root index"); ax.set_ylabel("V1 minus comparator (Gbit)")
        ax.set_xticks([1, 5, 10, 15, 20]); ax.grid(axis="y", alpha=.2); ax.legend(loc="upper center", bbox_to_anchor=(.5, -.25), ncol=2, frameon=False)
        fig.subplots_adjust(left=.20, right=.98, bottom=.32, top=.95)
        save(fig, "figure07_paired_roots", "Root-wise paired key differences, equally averaged across the four coverage levels")
    return figures


def report(root, rows, profiles):
    """Publish only the full paired panel, keeping every original measurement."""
    from hap_benchmark.io import digest, atomic_json, csv_write, read
    root=Path(root).resolve()
    data=analyze_rows(rows)
    if data["status"]!="complete" or len(profiles)!=400:
        raise ValueError("A complete matched CPU panel and all serial measurements are required")
    profiles=sorted(profiles,key=lambda r:(r["env_index"],r["coverage_pct"],r["method"]))
    if {(r["env_index"],r["coverage_pct"],r["method"]) for r in profiles}!={
            (r["env_index"],r["coverage_pct"],r["method"]) for r in rows}:
        raise ValueError("Unmatched serial measurements")
    seen={}
    for p in profiles:
        key=(p['env_index'],p['coverage_pct'])
        if p['corpus_id']!=seen.setdefault(key,p['corpus_id']):
            raise ValueError("Different controlled states on a paired case")
    pooled,timing=controlled_latency(profiles)
    points=pareto_points(data['metric_summary'],pooled)
    folder=root/'reports'/digest(dict(rows=data['rows'],profiles=profiles,
        producer=_sha(__file__),raw=[_sha(p['raw_path']) for p in profiles]))[:16]
    folder.mkdir(parents=True,exist_ok=True)
    index=folder/'report.json'
    if index.exists():
        prior=read(index)
        if not all(_sha(folder/k)==v for k,v in prior['artifacts'].items()):
            raise ValueError('Completed report artifacts changed')
    else:
        import tempfile
        # Stage figure output to avoid masking an interrupted report as complete.
        with tempfile.TemporaryDirectory(dir=folder) as scratch:
            figdir=Path(scratch)/'figures'
            figs=_figures(figdir,data,pooled,points)
            if len(figs)!=7:
                raise ValueError("Incomplete IEEE panel")
            (folder/'figures').mkdir(exist_ok=True)
            for f in figdir.iterdir():
                os.replace(f,folder/'figures'/f.name)
        raw_missions=[]
        for r in data['rows']:
            with np.load(r['trajectory_path'],allow_pickle=False) as arr:
                times=_latency(arr['latency_ns'])
            raw_missions.append(dict(r,**{'contended_'+k:v for k,v in times.items()}))
        for stem,table in (('missions',raw_missions),('metric_summary',data['metric_summary']+timing),
                ('paired_key',data['paired']),('paired_roots',data['paired_roots']),
                ('controlled_latency',pooled),('controlled_cases',profiles),('pareto',points)):
            csv_write(folder/(stem+'.csv'),table)
        macro=[r for r in data['metric_summary'] if r['metric']=='key_gbit' and r['coverage']=='macro']
        lines=['# CPU trajectory planning results','',
            'The panel contains 20 paired weather roots at 20%, 40%, 60% and 80% cloud coverage. '
            'Each root contributes one equally weighted four-coverage average per method. '
            'Intervals use 10,000 paired weather-root bootstrap draws and are pointwise.','',
            '| Method | Mean Gbit | SD | 95% CI | Clear s | Duration s | Blockage | Serial P99 ms |',
            '|---|---:|---:|---|---:|---:|---:|---:|']
        for r in sorted(macro,key=lambda item:-item['mean']):
            m=r['method']
            stats={s['metric']:s['mean'] for s in data['metric_summary'] if s['method']==m and s['coverage']=='macro'}
            cost=next(s['p99_ms'] for s in points if s['method']==m)
            lines.append(f"| {LABELS[m]} | {r['mean']:.4f} | {r['sd']:.4f} | {r['ci_low']:.4f}–{r['ci_high']:.4f} | "
                         f"{stats['clear_s']:.1f} | {stats['duration_s']:.1f} | {stats['blockage_ratio']:.2%} | {cost:.2f} |")
        lines+=['','## Paired differences against V1','']
        for r in data['paired']:
            if r['coverage']!='macro':
                continue
            m=r['comparator']
            diff={}
            for metric in ('clear_s','duration_s','blockage_ratio','key_per_joule_bits'):
                v={s['method']:s['mean'] for s in data['metric_summary'] if s['coverage']=='macro' and s['metric']==metric}
                diff[metric]=v[m]-v['ltr_v1']
            lines.append(f"- {LABELS[m]} minus LTR-EACEG V1 averaged {-r['mean']:+.4f} Gbit "
                f"(95% CI {-r['ci_high']:+.4f} to {-r['ci_low']:+.4f}). "
                f"Corresponding differences were {diff['clear_s']:+.1f} s of clear transmission, "
                f"{diff['duration_s']:+.1f} s of flight, {100*diff['blockage_ratio']:+.2f} percentage points of blockage "
                f"and {diff['key_per_joule_bits']:+.1f} bits/J.")
        lines+=['','Flight duration and blockage jointly determine clear time. The native PE estimate also depends on '
            'the link geometry along the trajectory and sample allocation. These paired summaries do not identify causality.',
            '', '## Scope','',
            'The key estimate is PE-limited. Composable security and general statistical superiority are unverified. '
            'The work budgets were fixed after development. One random stream per search cell captures no within-cell training or search variance. '
            'Serial timings use battery-stratified EACEG states replayed three times in a single worker. '
            'The deadline rate on this shared corpus does not establish onboard real-time performance. '
            'Mission memory is process peak RSS. Serial profiling memory includes the paired corpus and is a running high-water mark within each method process. '
            'File paired_key.csv records V1 minus comparator. The differences above use comparator minus V1.']
        (folder/'report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
        parts={f.relative_to(folder).as_posix():_sha(f) for f in folder.rglob('*') if f.is_file() and f!=index and not f.name.endswith('.tmp')}
        atomic_json(index,dict(status='COMPLETE_CPU_ONLY',missions=400,roots=20,
             figures=figs,artifacts=parts,composable_security_ready=False),immutable=True)
    pointer=dict(path=str(index.relative_to(root)),sha256=_sha(index))
    atomic_json(root/'latest_report.json',pointer)
    return pointer
