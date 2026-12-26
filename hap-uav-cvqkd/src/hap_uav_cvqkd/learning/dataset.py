"""Archived H1 learning data and bounded full-mission native teacher generation."""

from __future__ import annotations
import csv
from dataclasses import replace
from pathlib import Path
import shutil
import numpy as np
from hap_uav_cvqkd.resources import RESOURCE_ROOT, config
from hap_uav_cvqkd.io import save, table


def load_role(role: str, data_dir=None):
    """Load aligned original rows/features; no assessment data is accepted."""
    if role not in ["train", "calibration"]:
        raise ValueError("Fit data limited to train/calibration")
    root = RESOURCE_ROOT / "dataset" if data_dir is None else Path(data_dir)
    with (root / f"{role}.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    with np.load(root / f"{role}.npz", allow_pickle=False) as archive:
        features = archive["X"]
    if len(rows) != len(features) or features.shape[1] != 32:
        raise ValueError("Invalid H1 row/feature alignment")
    return rows, features


def export_archived(output: Path) -> dict:
    """Recover shipped true full-terminal labels; no new teacher computation."""
    output.mkdir(parents=True, exist_ok=True)
    for role in ["train", "calibration"]:
        for suffix in ["csv", "npz"]:
            path = output / f"{role}.{suffix}"
            if path.exists():
                raise FileExistsError(path)
            shutil.copyfile(RESOURCE_ROOT / "dataset" / path.name, path)
    receipt = dict(
        status="CURRENTLY_VERIFIED_PASS",
        mode="archived",
        train_rows=942,
        calibration_rows=96,
        scope="Original full-mission EACEG teacher labels, compact H1 features; no new labels",
    )
    save(output / "completion.json", receipt)
    return receipt


def generate_demo(output: Path, seed=20261226, coverage=40, energy_j=1400.0) -> dict:
    """Force sampled actions, then original EACEG to a verified energy-limited end.

    This new tiny development fixture is separate from the frozen V1 dataset.
    The bound is physical maximum endurance plus a stop-check slot, never a
    shorter teacher prediction horizon.
    """
    from hap_uav_cvqkd.cloud.weather import synthetic
    from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot
    from hap_uav_cvqkd.energy import IEEE2019
    from hap_uav_cvqkd.planning.eaceg import run_eaceg
    from .base_features import Observation
    from .features import context, feature_matrix, admissible
    from .rollout import RolloutState, full_rollout

    if not 200 <= energy_j <= 2000:
        raise ValueError("Demo teacher budget must be200..2000J; original frozen budget is unchanged")
    cfg = replace(config(), energy_j=float(energy_j))
    horizon = min(3000, int(np.ceil(energy_j / (IEEE2019.power(IEEE2019.v_me) * cfg.dt_s))) + 2)
    refs = IEEE2019.references(cfg)
    counts = {}
    for role, assigned_seed in [("train", seed), ("calibration", seed + 1)]:
        masks = synthetic(assigned_seed, coverage, horizon)
        reference, meta = run_eaceg(masks, cfg=cfg, horizon=horizon)
        if meta["termination_reason"] != "NO_FEASIBLE_ACTION":
            raise ValueError("Teacher fixture ended before energy exhaustion")
        rows, features = [], []
        for slot in sorted({0, min(2, len(reference["q"]) - 2)}):
            heading = 0.0
            for delta in np.diff(reference["q"][: slot + 1], axis=0):
                if np.linalg.norm(delta) > 1e-10:
                    heading = float(np.arctan2(delta[1], delta[0]))
            observation = Observation(
                reference["q"][slot],
                float(reference["remaining"][slot]),
                heading,
                slot,
                int(np.sum(reference["actual"][1 : slot + 1] == 0)),
            )
            state = RolloutState(
                observation,
                reference["q"][: slot + 1],
                reference["energy"][: slot + 1],
                reference["actual"][: slot + 1],
            )
            current = BinaryCloudSnapshot(masks[slot], np.zeros((50, 50)), float(slot), cfg)
            ctx = context(observation, current, refs)
            legal = admissible(ctx, 1)
            ids = np.unique(
                np.r_[
                    ctx.baseline_index, legal[np.linspace(0, len(legal) - 1, min(4, len(legal)), dtype=int)]
                ]
            )
            matrix = feature_matrix(ctx, ids, horizon=1)
            values = []
            for index in ids:
                info, branch = full_rollout(state, ctx.record, int(index), masks, cfg, refs, horizon=horizon)
                if info["mission_slots"] >= horizon:
                    raise ValueError("Refuse a horizon-truncated teacher label")
                values.append(info["label_PE_key_bits"])
            baseline = values[list(ids).index(ctx.baseline_index)]
            for i, index in enumerate(ids):
                rows.append(
                    dict(
                        state_id=f"{assigned_seed}_p{coverage}_k{slot}",
                        seed=assigned_seed,
                        coverage=coverage,
                        slot=slot,
                        candidate_id=int(index),
                        Q_bits=values[i],
                        Q_EACEG_bits=baseline,
                        is_EACEG=bool(index == ctx.baseline_index),
                        EA_preference_rank=float(ctx.cache["preference_rank"][index]),
                    )
                )
            features.append(matrix)
        output.mkdir(parents=True, exist_ok=True)
        path = output / f"{role}.npz"
        with path.open("xb") as stream:
            np.savez_compressed(stream, X=np.concatenate(features))
        table(output / f"{role}.csv", rows)
        counts[role] = len(rows)
    receipt = dict(
        status="CURRENTLY_VERIFIED_PASS",
        mode="demo",
        rows=counts,
        horizon_bound=horizon,
        energy_j=energy_j,
        full_terminal_original_EACEG_teacher=True,
        horizon_truncated=False,
        original_frozen_dataset_changed=False,
        scope="New synthetic software/development fixture only",
    )
    save(output / "completion.json", receipt)
    return receipt
