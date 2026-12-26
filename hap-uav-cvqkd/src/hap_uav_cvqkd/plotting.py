"""Saved-data IEEE single-column figures and physical-clock trajectory GIFs."""

from __future__ import annotations
import csv
from pathlib import Path
import numpy as np
from .resources import RESOURCE_ROOT, read, sha, config, verify_resources
from .io import save
from .simulation.mission import ALGORITHMS

COLORS = {
    "DG": "#4F5459",
    "EG": "#8777A1",
    "EDG": "#BF8146",
    "CE-EG": "#315C85",
    "EACEG": "#D55E00",
    "LTR-EACEG": "#009E73",
}
MARKERS = dict(zip(ALGORITHMS, ["o", "s", "^", "v", "P", "*"]))


def _pyplot():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 7.5,
            "axes.labelsize": 8,
            "xtick.labelsize": 7,
            "ytick.labelsize": 7,
            "legend.fontsize": 6.5,
            "axes.linewidth": 0.6,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "path.simplify": False,
            "savefig.facecolor": "white",
        }
    )
    return plt


def _rows(name):
    with (RESOURCE_ROOT / "tables" / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def _legend(ax):
    handles, labels = ax.get_legend_handles_labels()
    labels = [s + " (Proposed)" if s == "LTR-EACEG" else s for s in labels]
    ax.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, frameon=False)


def _export(fig, output, name, plt):
    from PIL import Image

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ax in fig.axes:
        box = ax.get_tightbbox(renderer)
        if box.x0 < -0.5 or box.y0 < -0.5 or box.x1 > fig.bbox.width + 0.5 or box.y1 > fig.bbox.height + 0.5:
            raise ValueError(f"Figure text/legend exceeds canvas: {name}")
    output.mkdir(parents=True, exist_ok=True)
    for suffix in ["pdf", "png"]:
        path = output / f"{name}.{suffix}"
        if path.exists():
            raise FileExistsError(path)
        metadata = (
            {"Creator": "hap-uav-cvqkd", "CreationDate": None, "ModDate": None} if suffix == "pdf" else None
        )
        fig.savefig(path, dpi=600, metadata=metadata)
    with Image.open(output / f"{name}.png") as image:
        dpi = image.info["dpi"]
        if not all(abs(d - 600) < 0.05 for d in dpi):
            raise ValueError("Incorrect PNG export DPI")
    receipt = dict(
        name=name,
        width_in=float(fig.get_size_inches()[0]),
        height_in=float(fig.get_size_inches()[1]),
        PNG_dpi=list(dpi),
        PDF_sha256=sha(output / f"{name}.pdf"),
        PNG_sha256=sha(output / f"{name}.png"),
    )
    plt.close(fig)
    return receipt


def figures(output: Path) -> dict:
    """Replot exactly the archived ten-seed six-method development observations."""
    verify_resources()
    plt = _pyplot()
    statistics, receipts, plotted = _rows("aggregate_statistics.csv"), [], []
    coverage = [20, 40, 60, 80]
    for filename, metric, ylabel in [
        ("key_yield", "estimated_key_Gbit", "PE-limited key estimate\n(Gbit/mission)"),
        ("blockage", "actual_blockage_ratio_percent", "Experienced cloud blockage (%)"),
    ]:
        fig, ax = plt.subplots(figsize=(3.5, 2.8))
        fig.subplots_adjust(left=0.18, right=0.98, bottom=0.36, top=0.97)
        for name in ALGORITHMS:
            selected = [
                next(
                    r
                    for r in statistics
                    if r["algorithm"] == name and r["metric"] == metric and int(r["coverage_percent"]) == p
                )
                for p in coverage
            ]
            y, lo, hi = [
                np.array([float(r[key]) for r in selected]) for key in ["mean", "ci_lower", "ci_upper"]
            ]
            artist = ax.errorbar(
                coverage,
                y,
                yerr=[y - lo, hi - y],
                color=COLORS[name],
                marker=MARKERS[name],
                markersize=4 if name != "LTR-EACEG" else 6,
                linewidth=1.15 if name == "LTR-EACEG" else 0.8,
                elinewidth=0.5,
                capsize=1.7,
                label=name,
            )
            np.testing.assert_array_equal(artist.lines[0].get_ydata(), y)
            plotted.append(
                dict(figure=filename, algorithm=name, coverage=coverage, mean=y, ci_lower=lo, ci_upper=hi)
            )
        ax.set(xlabel="Spatial cloud coverage (%)", ylabel=ylabel, xticks=coverage, xlim=(17, 83))
        ax.spines[["right", "top"]].set_visible(False)
        ax.grid(axis="y", color="#dddddd", lw=0.4)
        _legend(ax)
        receipts.append(_export(fig, output, filename, plt))
    for filename, metric, ylabel in [
        ("energy", "propulsion_energy_kJ", "Propulsion energy (kJ)"),
        ("duration", "mission_duration_s", "Mission duration (s)"),
    ]:
        fig, ax = plt.subplots(figsize=(3.5, 2.8))
        fig.subplots_adjust(left=0.18, right=0.98, bottom=0.36, top=0.97)
        for name in ALGORITHMS:
            rr = [
                next(
                    r
                    for r in statistics
                    if r["algorithm"] == name and r["metric"] == metric and int(r["coverage_percent"]) == p
                )
                for p in coverage
            ]
            values = np.array([float(r["mean"]) for r in rr])
            ax.plot(
                coverage, values, color=COLORS[name], marker=MARKERS[name], markersize=4, lw=0.9, label=name
            )
            plotted.append(dict(figure=filename, algorithm=name, coverage=coverage, mean=values))
        ax.set(xlabel="Spatial cloud coverage (%)", ylabel=ylabel, xticks=coverage)
        ax.spines[["right", "top"]].set_visible(False)
        ax.grid(axis="y", color="#dddddd", lw=0.4)
        _legend(ax)
        receipts.append(_export(fig, output, filename, plt))
    # Each trajectory uses all original vertices and its own native mission end.
    for p in coverage:
        fig, ax = plt.subplots(figsize=(3.5, 3.3))
        fig.subplots_adjust(left=0.16, right=0.98, bottom=0.30, top=0.91)
        with np.load(RESOURCE_ROOT / "representative_clouds.npz", allow_pickle=False) as archive:
            mask = archive[f"p{p}"][0]
        from matplotlib.colors import ListedColormap

        alpha = (config().cloud_screen_altitude_m - config().uav_altitude_m) / (
            config().hap_altitude_m - config().uav_altitude_m
        )
        beta = 1 - alpha
        edges = (np.linspace(0, 2000, 51) - alpha * 1000) / beta / 1000
        ax.pcolormesh(
            edges,
            edges,
            mask,
            cmap=ListedColormap(["white", "#DCE5EC"]),
            vmin=0,
            vmax=1,
            shading="flat",
            linewidth=0,
        )
        for name in ALGORITHMS:
            with np.load(RESOURCE_ROOT / "missions" / f"{name}_p{p}.npz", allow_pickle=False) as archive:
                q = archive["q"]
            (line,) = ax.plot(
                q[:, 0] / 1000,
                q[:, 1] / 1000,
                color=COLORS[name],
                lw=1.05 if name == "LTR-EACEG" else 0.7,
                label=name,
            )
            np.testing.assert_array_equal(line.get_xydata(), q / 1000)
        ax.plot(0.3, 0.4, "ko", ms=2.5)
        ax.plot(1, 1, "k+", ms=4)
        ax.set(
            xlim=(0, 2),
            ylim=(0, 2),
            aspect="equal",
            xlabel="UAV x (km)",
            ylabel="UAV y (km)",
            title=f"{p}% mean coverage; cloud snapshot t=0",
        )
        _legend(ax)
        receipts.append(_export(fig, output, f"trajectories_p{p}", plt))
    # Archived matched serial runtime is kept distinct from any new timing run.
    rows = _rows("per_mission_results.csv")
    fig, ax = plt.subplots(figsize=(3.5, 2.7))
    fig.subplots_adjust(left=0.18, right=0.98, bottom=0.32, top=0.96)
    times = [
        float(next(r for r in rows if r["algorithm"] == name)["mean_online_latency_ms"])
        for name in ALGORITHMS
    ]
    ax.bar(np.arange(6), times, color=[COLORS[n] for n in ALGORITHMS], width=0.65)
    ax.set_xticks(
        np.arange(6), ["DG", "EG", "EDG", "CE-EG", "EACEG", "LTR-EACEG\n(Proposed)"], rotation=35, ha="right"
    )
    ax.set_ylabel("Archived mean online latency (ms)")
    ax.spines[["right", "top"]].set_visible(False)
    receipts.append(_export(fig, output, "runtime", plt))
    receipts.append(system_model(output, plt))
    result = dict(
        status="CURRENTLY_VERIFIED_PASS",
        algorithms=list(ALGORITHMS),
        proposed="LTR-EACEG",
        palette=COLORS,
        source_cohort="10 exposed development seeds,240missions",
        error_bars="95% seed-bootstrap CI,10000resamples",
        H4_data_used=False,
        single_column_width_in=3.5,
        figures=receipts,
        plotted_statistics=plotted,
        scientific_simulations_or_fits=0,
        source_table_sha256=sha(RESOURCE_ROOT / "tables/aggregate_statistics.csv"),
    )
    save(output / "figure_receipt.json", result)
    return dict(
        status=result["status"],
        figure_count=len(receipts),
        proposed=result["proposed"],
        PNG_dpi=600,
        width_in=3.5,
    )


def system_model(output, plt):
    """Schematic of the recorded geometry, explicitly not drawn to scale."""
    from matplotlib.patches import Ellipse

    fig, ax = plt.subplots(figsize=(3.5, 2.5))
    fig.subplots_adjust(left=0.04, right=0.96, bottom=0.08, top=0.94)
    ax.set(xlim=(0, 2), ylim=(0, 2.1))
    ax.axhline(0.15, color="#777777", lw=0.8)
    ax.plot([1, 1], [1.9, 0.15], "--", color="#aaaaaa", lw=0.7)
    ax.plot([1, 0.38], [1.9, 0.42], color="#315C85", lw=1.5)
    for x, y, w in [(0.9, 0.85, 0.65), (1.4, 1.0, 0.65), (0.4, 1.12, 0.55)]:
        ax.add_patch(Ellipse((x, y), w, 0.19, color="#DCE5EC", ec="#95A7B7", lw=0.6))
    ax.plot(1, 1.9, "^", color="#315C85", ms=9)
    ax.text(1.1, 1.87, "HAP transmitter\n20 km", va="center")
    ax.plot(0.38, 0.42, "s", color=COLORS["LTR-EACEG"], ms=7)
    ax.text(0.1, 0.23, "UAV receiver, 1 km", va="center")
    ax.text(1.25, 0.6, "Dynamic cloud screen\n2 km", ha="center")
    ax.text(1.85, 0.17, "Ground", ha="right", va="bottom")
    ax.text(0.05, 2.02, "Geometry schematic; not to scale", fontsize=7)
    ax.axis("off")
    return _export(fig, output, "system_model", plt)


def animate(output: Path, coverage=40, frames=45) -> dict:
    """Render original EACEG/LTR full paths on a common actual-cloud clock."""
    if coverage not in [20, 40, 60, 80] or not 2 <= frames <= 200:
        raise ValueError("Supported coverage and frame count2..200 required")
    from PIL import Image
    from matplotlib.colors import ListedColormap
    from .cloud.weather import representative

    plt = _pyplot()
    masks = representative(coverage)
    names = ["EACEG", "LTR-EACEG"]
    paths = {}
    for name in names:
        with np.load(RESOURCE_ROOT / "missions" / f"{name}_p{coverage}.npz", allow_pickle=False) as archive:
            paths[name] = {key: archive[key] for key in ["q", "actual", "energy"]}
    maximum = max(len(a["q"]) - 1 for a in paths.values())
    slots = np.unique(np.rint(np.linspace(0, maximum, frames)).astype(int))
    images = []
    alpha = 1 / 19
    edges = (np.array([0, 2000]) - alpha * 1000) / (1 - alpha) / 1000
    for slot in slots:
        fig, axes = plt.subplots(1, 2, figsize=(7, 3.0), dpi=120)
        fig.subplots_adjust(left=0.07, right=0.99, top=0.84, bottom=0.17, wspace=0.23)
        for ax, name in zip(axes, names):
            a = paths[name]
            end = len(a["q"]) - 1
            index = min(int(slot), end)
            q = a["q"][: index + 1]
            ax.imshow(
                masks[slot],
                origin="lower",
                extent=[edges[0], edges[1], edges[0], edges[1]],
                cmap=ListedColormap(["white", "#DCE5EC"]),
                vmin=0,
                vmax=1,
                interpolation="nearest",
            )
            ax.plot(q[:, 0] / 1000, q[:, 1] / 1000, color=COLORS[name], lw=1.0)
            ax.plot(
                q[-1, 0] / 1000, q[-1, 1] / 1000, "o", color=COLORS[name] if slot <= end else "#777777", ms=4
            )
            clear = int(np.sum(a["actual"][1 : index + 1] == 0))
            ax.set(
                xlim=(0, 2),
                ylim=(0, 2),
                xlabel="x (km)",
                ylabel="y (km)",
                title=name + (" (Proposed)" if name == "LTR-EACEG" else ""),
            )
            ax.text(
                0.02,
                0.02,
                f"Clear: {clear} s" + (" | ENDED" if slot > end else ""),
                transform=ax.transAxes,
                fontsize=7,
            )
        fig.suptitle(f"Exposed development seed529959808 | {coverage}% mean coverage | t={slot}s", fontsize=9)
        fig.canvas.draw()
        images.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()))
        plt.close(fig)
    output.mkdir(parents=True, exist_ok=True)
    path = output / f"trajectory_p{coverage}.gif"
    if path.exists():
        raise FileExistsError(path)
    images[0].save(
        path, save_all=True, append_images=images[1:], duration=150, loop=0, disposal=2, optimize=False
    )
    with Image.open(path) as movie:
        count = movie.n_frames
        for frame in range(count):
            movie.seek(frame)
            movie.load()
    if count != len(slots):
        raise ValueError("GIF frame/clock mismatch")
    result = dict(
        status="CURRENTLY_VERIFIED_PASS",
        coverage=coverage,
        algorithms=names,
        proposed="LTR-EACEG",
        proposed_color=COLORS["LTR-EACEG"],
        frames=count,
        physical_slots=slots.tolist(),
        GIF_sha256=sha(path),
        actual_cloud_frames=True,
        full_original_vertices=True,
        own_mission_ends_retained=True,
        no_new_transmission_after_mission_end=True,
    )
    save(output / f"trajectory_p{coverage}_receipt.json", result)
    return result
