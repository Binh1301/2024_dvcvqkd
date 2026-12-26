"""Native DG/EG/EDG/CE-EG candidates, selectors and mission runner."""

from dataclasses import asdict
from functools import lru_cache
from time import perf_counter
import numpy as np
from hap_uav_cvqkd.energy.rotary_wing import (
    IEEE2019,
    LEGACY2018,
    DEFAULT_CONFIG,
    EnergyModel,
    energy_validation,
)
from hap_uav_cvqkd.cloud.geometry import DemoConfig
from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot, select_cloud_aware, fixed_choice
from .regions import PredictedClearRegion, escape_choice

NAMES = ["Stationary", "DG", "EG", "EDG", "AEG", "CE-EG"]


def adaptive_weight(remaining, budget, lambda0=0.03, lambda_max=0.3):
    if not (
        np.isfinite(remaining)
        and np.isfinite(budget)
        and 0 <= remaining <= budget
        and budget > 0
        and np.isfinite(lambda0)
        and lambda0 >= 0
        and np.isfinite(lambda_max)
        and lambda_max >= lambda0
    ):
        raise ValueError("Invalid adaptive energy weight arguments")
    return float(min(lambda_max, lambda0 / max(remaining / budget, 0.1)))


@lru_cache(maxsize=16)
def candidate_offsets(vmax, dt, directions, model=IEEE2019, dense=False):
    """Finite sampled disk; retain original rings/angles and add Vme and Vmr."""
    radii = (
        np.unique(
            np.r_[vmax * np.array([0.25, 0.5, 0.75, 1.0]), min(model.v_me, vmax), min(model.v_mr, vmax)]
        )
        * dt
    )
    angles = np.arange(directions) * 360 / directions
    if dense:
        radii = np.unique(np.r_[radii, np.arange(1.0, vmax * dt + 1e-10, 1.0)])
        angles = np.unique(np.r_[angles, np.arange(0.0, 360.0, 1.0)])
    radians = np.deg2rad(angles)
    offsets = (radii[:, None, None] * np.column_stack((np.cos(radians), np.sin(radians)))[None]).reshape(
        -1, 2
    )
    offsets.flags.writeable = False
    return offsets


@lru_cache(maxsize=16)
def extra_candidate_offsets(vmax, dt, directions, model=IEEE2019):
    coarse = candidate_offsets(vmax, dt, directions, model, False)
    offsets = candidate_offsets(vmax, dt, directions, model, True)
    keep = ~np.isclose(offsets[:, None, :], coarse[None], rtol=0, atol=1e-11).all(axis=2).any(axis=1)
    extra = offsets[keep]
    extra.flags.writeable = False
    return extra


def candidates(q, remaining, heading=0.0, cfg=DEFAULT_CONFIG, model=IEEE2019, dense=False):
    q = np.asarray(q, float)
    if (
        q.shape != (2,)
        or not np.isfinite(q).all()
        or np.any(q < 0)
        or np.any(q > cfg.side_m)
        or not np.isfinite(remaining)
        or remaining < 0
    ):
        raise ValueError("Finite in-domain state and nonnegative remaining energy required")
    offsets = candidate_offsets(cfg.vmax_m_s, cfg.dt_s, cfg.directions, model, dense)
    toward = np.asarray(cfg.center_xy) - q
    dist = np.linalg.norm(toward)
    center_point = (
        np.asarray(cfg.center_xy)
        if dist <= cfg.vmax_m_s * cfg.dt_s
        else q + toward / dist * cfg.vmax_m_s * cfg.dt_s
    )
    if dense:
        # Keep the coarse ordering exactly; append only additional sampled points.
        coarse = candidate_offsets(cfg.vmax_m_s, cfg.dt_s, cfg.directions, model, False)
        extra = extra_candidate_offsets(cfg.vmax_m_s, cfg.dt_s, cfg.directions, model)
        raw = np.vstack((q, q + coarse, center_point, q + extra))
    else:
        raw = np.vstack((q, q + offsets, center_point))
    d = np.linalg.norm(raw - q, axis=1)
    E = cfg.dt_s * model.power(d / cfg.dt_s)
    D = np.linalg.norm(raw - np.asarray(cfg.center_xy), axis=1)
    inside = np.all((raw >= 0) & (raw <= cfg.side_m), axis=1)
    speed_ok = d <= cfg.vmax_m_s * cfg.dt_s + 1e-9
    angle = np.arctan2(raw[:, 1] - q[1], raw[:, 0] - q[0])
    angle[d < 1e-10] = heading
    turn = np.abs(np.arctan2(np.sin(angle - heading), np.cos(angle - heading)))
    return dict(
        q=raw,
        d=d,
        E=E,
        D=D,
        inside=inside,
        speed_ok=speed_ok,
        feasible=inside & speed_ok & (E <= remaining),
        angle=angle,
        turn=turn,
    )


def select_candidate(q, remaining, heading, algorithm, current, weight=0.03, model=IEEE2019, references=None):
    algorithm = NAMES.index(algorithm) if isinstance(algorithm, str) else int(algorithm)
    if algorithm not in range(6):
        raise ValueError("Unknown policy")
    effective = 2 if algorithm == 5 else algorithm
    cfg = current.config
    refs = model.references(cfg) if references is None else references
    prediction = current.predict_one_step()
    coarse = candidates(q, remaining, heading, cfg, model)
    first = select_cloud_aware(
        coarse,
        effective,
        current,
        weight,
        references=refs,
        prediction=prediction,
        cloud_mode="one_step_prediction",
    )
    r = first
    dense = False
    recovered = 0
    if algorithm and not first["clear_feasible"].any():
        dense = True
        r = select_cloud_aware(
            candidates(q, remaining, heading, cfg, model, dense=True),
            effective,
            current,
            weight,
            references=refs,
            prediction=prediction,
            cloud_mode="one_step_prediction",
        )
        recovered = int(r["clear_feasible"].sum())
    mode = ("CLEAR_DENSE" if dense else "CLEAR_COARSE") if r["clear_feasible"].any() else r["selection_mode"]
    if algorithm == 0:
        mode = r["selection_mode"]
    escape = no_region = False
    before = after = np.nan
    if algorithm == 5 and r["selected"] is not None and not r["clear_feasible"].any():
        region = PredictedClearRegion(prediction)
        if region.empty:
            no_region = True
            r["selected"] = fixed_choice(r, 2, r["feasible"])
            mode = "NO_CLEAR_REGION_EG_FALLBACK"
        else:
            distances = np.full(len(r["q"]), np.inf)
            f = r["feasible"]
            distances[f] = region.distances(r["q"][f])
            r["selected"] = escape_choice(r, distances)
            escape = True
            mode = "ESCAPE"
            before = float(region.distances(np.asarray(q)[None])[0])
            after = float(distances[r["selected"]])
    j = r["selected"]
    assert j is None or r["feasible"][j]
    assert (
        not algorithm
        or j is None
        or not r["clear_feasible"].any()
        or r["candidate_predicted_blockage"][j] == 0
    )
    assert not escape or (dense and recovered == 0)
    r.update(
        adaptive_mode=mode,
        dense_search=dense,
        dense_clear_recovered=recovered,
        escape_mode=escape,
        no_clear_region=no_region,
        distance_to_clear_before=before,
        distance_to_clear_after=after,
        coarse_feasible=int(coarse["feasible"].sum()),
        coarse_clear=int(first["clear_feasible"].sum()),
    )
    return r


def run_mission(algorithm, masks, intensity=None, cfg=None, horizon=3000, lambda_edg=0.03, model=IEEE2019):
    """Return (NPZ-safe arrays, metadata); Actual is queried after path selection.

    ``intensity`` is the existing nonnegative attenuation diagnostic. Binary mask
    labels exclusively determine blockage; no attenuation threshold is applied.
    """
    cfg = DEFAULT_CONFIG if cfg is None else cfg
    algorithm = NAMES.index(algorithm) if isinstance(algorithm, str) else int(algorithm)
    if algorithm not in range(6) or type(horizon) is not int or horizon < 1:
        raise ValueError("Valid algorithm and positive integer horizon required")
    masks = np.asarray(masks)
    if (
        masks.ndim != 3
        or len(masks) < horizon + 1
        or not np.isin(masks, [0, 1]).all()
        or not np.isfinite(lambda_edg)
        or lambda_edg < 0
    ):
        raise ValueError("Resolved binary sequence through the arrival horizon required")
    if intensity is not None:
        intensity = np.asarray(intensity)
        if intensity.shape != masks.shape or not np.isfinite(intensity).all() or np.any(intensity < 0):
            raise ValueError("Matching resolved nonnegative diagnostics required")
    empty = np.zeros(masks.shape[1:])
    refs = model.references(cfg)
    q = np.asarray(cfg.initial_xy, float).copy()
    remaining = cfg.energy_j
    heading = 0.0
    states = [
        dict(q=q.copy(), remaining=remaining, energy=0.0, distance=float(np.linalg.norm(q - cfg.center_xy)))
    ]
    decisions = []
    queries = []
    terminal = {}
    elapsed = 0.0
    termination = "HORIZON_REACHED"
    for k in range(horizon):
        t0 = perf_counter()
        weight = adaptive_weight(remaining, cfg.energy_j) if algorithm == 4 else lambda_edg
        current = BinaryCloudSnapshot(
            masks[k], empty if intensity is None else intensity[k], k * cfg.dt_s, cfg
        )
        queries.append(k * cfg.dt_s)
        r = select_candidate(q, remaining, heading, algorithm, current, weight, model, refs)
        seconds = perf_counter() - t0
        elapsed += seconds
        j = r["selected"]
        if j is None:
            termination = "NO_FEASIBLE_HOVER" if algorithm == 0 else "NO_FEASIBLE_ACTION"
            terminal = dict(
                slot=k,
                feasible=int(r["feasible"].sum()),
                dense_search=r["dense_search"],
                mode=r["adaptive_mode"],
                remaining_j=float(remaining),
            )
            break
        decisions.append(
            dict(
                selected=int(j),
                weight=weight,
                rho=remaining / cfg.energy_j,
                current_selected=int(r["candidate_blockage"][j]),
                predicted_selected=int(r["candidate_predicted_blockage"][j]),
                fallback=r["selection_mode"] == "FALLBACK_ALL",
                mode=r["adaptive_mode"],
                dense_search=r["dense_search"],
                dense_clear_recovered=r["dense_clear_recovered"],
                escape=r["escape_mode"],
                no_clear_region=r["no_clear_region"],
                clear_distance_before=r["distance_to_clear_before"],
                clear_distance_after=r["distance_to_clear_after"],
                coarse_feasible=r["coarse_feasible"],
                coarse_clear=r["coarse_clear"],
                total_proposals=len(r["q"]),
                feasible=int(r["feasible"].sum()),
                predicted_clear=int(r["clear_feasible"].sum()),
                predicted_blocked=int((r["feasible"] & (r["candidate_predicted_blockage"] == 1)).sum()),
                selection_time_s=seconds,
            )
        )
        energy = float(r["E"][j])
        remaining -= energy
        assert remaining >= 0 and energy >= float(model.power(model.v_me)) * cfg.dt_s - 1e-8
        q = r["q"][j].copy()
        if r["d"][j] > 1e-10:
            heading = float(r["angle"][j])
        states.append(dict(q=q.copy(), remaining=remaining, energy=energy, distance=float(r["D"][j])))
    a = {key: np.array([r[key] for r in states]) for key in ["q", "remaining", "energy", "distance"]}
    keys = (
        decisions[0].keys()
        if decisions
        else [
            "selected",
            "weight",
            "rho",
            "current_selected",
            "predicted_selected",
            "fallback",
            "mode",
            "dense_search",
            "dense_clear_recovered",
            "escape",
            "no_clear_region",
            "clear_distance_before",
            "clear_distance_after",
            "coarse_feasible",
            "coarse_clear",
            "total_proposals",
            "feasible",
            "predicted_clear",
            "predicted_blocked",
            "selection_time_s",
        ]
    )
    for key in keys:
        a[key] = np.array([r[key] for r in decisions])
    K = len(states) - 1
    a["actual"] = np.array(
        [
            BinaryCloudSnapshot(masks[n], empty, n * cfg.dt_s, cfg).sample_blockage(a["q"][n : n + 1])[0]
            for n in range(K + 1)
        ],
        np.uint8,
    )
    a["clear_total"] = np.r_[0.0, np.cumsum(a["actual"][1:] == 0) * cfg.dt_s]
    a["blocked_total"] = np.r_[0.0, np.cumsum(a["actual"][1:] == 1) * cfg.dt_s]
    assert K * cfg.dt_s <= cfg.energy_j / float(model.power(model.v_me)) + 1e-8
    return a, dict(
        algorithm=NAMES[algorithm],
        algorithm_id=algorithm,
        termination_reason=termination,
        terminal=terminal,
        selection_time_s=elapsed,
        decision_query_times=queries,
        actual_evaluated_after_path_frozen=True,
        cloud_mode="one_step_prediction",
        energy_profile=asdict(model),
        D_ref_m=refs[0],
        E_ref_J=refs[1],
        mission_slots=K,
        action_energy="dt*P(norm(q_next-q)/dt), no LCE or transition speed",
        tie_break="objective tolerance1e-10; center distance tolerance1e-10; generation index",
        escape_tie="distance-to-clear tolerance1e-10; energy tolerance1e-10; center distance tolerance1e-10; index",
    )
