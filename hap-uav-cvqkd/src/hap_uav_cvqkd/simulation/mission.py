"""Native six-controller execution with actual-arrival service accounting."""

from __future__ import annotations
from dataclasses import replace
import numpy as np
from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot
from hap_uav_cvqkd.energy import IEEE2019
from hap_uav_cvqkd.learning.base_features import Observation
from hap_uav_cvqkd.learning.ranker import load_frozen, frozen_selection
from hap_uav_cvqkd.learning.rollout import apply_action
from hap_uav_cvqkd.planning.baselines import run_mission as native_baseline
from hap_uav_cvqkd.planning.eaceg import run_eaceg
from hap_uav_cvqkd.planning.ltr_eaceg import select
from hap_uav_cvqkd.resources import config

ALGORITHMS = ("DG", "EG", "EDG", "CE-EG", "EACEG", "LTR-EACEG")


def run_ltr(masks: np.ndarray, cfg, horizon: int, *, trace=False) -> tuple[dict, dict]:
    """Execute frozen H1/policy1 hybrid; only current masks enter each decision."""
    model = load_frozen()
    spec = frozen_selection()["selected_hybrid"]
    refs = IEEE2019.references(cfg)
    q = np.asarray(cfg.initial_xy, float).copy()
    remaining, heading, clear = cfg.energy_j, 0.0, 0
    arrays = dict(q=[q.copy()], energy=[0.0], remaining=[remaining])
    records, traces = [], []
    empty = np.zeros(masks.shape[1:])
    termination = "HORIZON_REACHED"
    for slot in range(horizon):
        current = BinaryCloudSnapshot(masks[slot], empty, slot * cfg.dt_s, cfg)
        if slot:
            clear += int(current.sample_blockage(q[None])[0]) == 0
        observation = Observation(q, remaining, heading, slot, int(clear))
        record = select(
            observation,
            current,
            model,
            kind=spec["kind"],
            policy=spec["policy"],
            horizon=spec["horizon"],
            schema=spec["schema"],
            threshold=spec["threshold"],
            references=refs,
            return_features=trace,
        )
        index = record["selected"]
        if index is None:
            termination = "NO_FEASIBLE_ACTION"
            break
        if trace:
            traces.append(
                {
                    k: record[k]
                    for k in [
                        "q",
                        "feasible",
                        "eligible",
                        "candidate_predicted_blockage",
                        "rank_scores",
                        "score_indices",
                        "feature_matrix",
                    ]
                }
            )
        q, remaining, heading, used = apply_action(observation, record, index)
        for name, value in [("q", q.copy()), ("energy", used), ("remaining", remaining)]:
            arrays[name].append(value)
        records.append(
            dict(
                selected=int(index),
                baseline_selected=int(record["baseline_index"]),
                override=bool(record["AI_override"]),
                rank_margin=float(record["rank_margin"]),
                predicted_selected=int(record["candidate_predicted_blockage"][index]),
                predicted_clear=int(record["clear_feasible"].sum()),
            )
        )
    arrays = {k: np.asarray(v) for k, v in arrays.items()}
    for key in records[0] if records else []:
        arrays[key] = np.asarray([r[key] for r in records])
    iy, ix = BinaryCloudSnapshot(masks[0], empty, 0.0, cfg).indices(arrays["q"])
    arrays["actual"] = masks[np.arange(len(arrays["q"])), iy, ix].astype(np.uint8)
    return arrays, dict(algorithm="LTR-EACEG", termination_reason=termination, traces=traces)


def run(algorithm: str, masks: np.ndarray, *, cfg=None, horizon=None, trace=False) -> tuple[dict, dict]:
    """Run exactly one native strategy; horizon-limited demos are labeled explicitly."""
    if algorithm not in ALGORITHMS:
        raise ValueError(f"Expected one of {ALGORITHMS}")
    cfg = config() if cfg is None else cfg
    horizon = min(3000, len(masks) - 1) if horizon is None else horizon
    if type(horizon) is not int or not 1 <= horizon <= 3000:
        raise ValueError("Integer mission horizon 1..3000 required")
    masks = np.asarray(masks)
    if masks.ndim != 3 or len(masks) < horizon + 1 or not np.isin(masks, [0, 1]).all():
        raise ValueError("Resolved binary frames through the arrival horizon required")
    if algorithm == "LTR-EACEG":
        arrays, meta = run_ltr(masks, cfg, horizon, trace=trace)
    elif algorithm == "EACEG":
        arrays, meta = run_eaceg(masks, cfg=cfg, horizon=horizon)
    else:
        arrays, meta = native_baseline(
            algorithm, masks, cfg=cfg, horizon=horizon, lambda_edg=0.03, model=IEEE2019
        )
    arrays["clear_total"] = np.r_[0.0, np.cumsum(arrays["actual"][1:] == 0) * cfg.dt_s]
    arrays["blocked_total"] = np.r_[0.0, np.cumsum(arrays["actual"][1:] == 1) * cfg.dt_s]
    validate(arrays, cfg)
    meta["horizon_truncated"] = meta["termination_reason"] == "HORIZON_REACHED"
    return arrays, meta


def validate(arrays: dict, cfg) -> None:
    """Check native geography, speed, propulsion energy and remaining budget."""
    q = arrays["q"]
    speed = np.linalg.norm(np.diff(q, axis=0), axis=1) / cfg.dt_s
    if np.any(q < 0) or np.any(q > cfg.side_m) or np.any(speed > cfg.vmax_m_s + 1e-8):
        raise ValueError("Geography/speed constraint violation")
    if np.any(arrays["remaining"] < 0) or arrays["energy"].sum() > cfg.energy_j + 2e-6:
        raise ValueError("Propulsion energy constraint violation")
    np.testing.assert_allclose(arrays["energy"][1:], cfg.dt_s * IEEE2019.power(speed), rtol=3e-13, atol=3e-9)


def metrics(arrays: dict, cfg=None, *, key=None) -> dict:
    """Completed arrival-slot service, without adding post-mission transmission."""
    cfg = config() if cfg is None else cfg
    slots = len(arrays["q"]) - 1
    clear = int(np.sum(arrays["actual"][1:] == 0))
    return dict(
        mission_duration_s=slots * cfg.dt_s,
        clear_duration_s=clear * cfg.dt_s,
        experienced_blockage_percent=100 * (slots - clear) / slots if slots else None,
        propulsion_energy_j=float(arrays["energy"].sum()),
        PE_key_estimate_bits=key,
    )
