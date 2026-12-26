"""Original EACEG selector and fixed-grid rollout, unchanged equations."""

from dataclasses import asdict, dataclass
from time import perf_counter
import numpy as np
from hap_uav_cvqkd.planning.baselines import IEEE2019, DEFAULT_CONFIG, candidates
from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot, select_cloud_aware, fixed_choice
from hap_uav_cvqkd.planning.regions import PredictedClearRegion


@dataclass(frozen=True)
class Weights:
    alpha: float = 0.60
    beta: float = 0.25
    gamma: float = 0.15

    def __post_init__(self):
        w = np.asarray([self.alpha, self.beta, self.gamma], float)
        if not np.isfinite(w).all() or np.any(w < 0) or abs(w.sum() - 1) > 1e-12:
            raise ValueError("Finite nonnegative weights summing to one required")


WEIGHTS = {
    f"W{i + 1}": Weights(*v)
    for i, v in enumerate(
        [
            (0.5, 0.3, 0.2),
            (0.6, 0.25, 0.15),
            (0.7, 0.2, 0.1),
            (0.8, 0.15, 0.05),
            (0.5, 0.4, 0.1),
            (0.7, 0.25, 0.05),
        ]
    )
}


def select_eaceg(q, remaining, heading, current, weights=Weights(), references=None):
    """One current snapshot only: hard Clear-first, then the weighted objective.

    Reuses exactly the baseline coarse/dense trigger and candidate ordering.
    Ties: score tolerance1e-10, center distance tolerance1e-10, generation index.
    ``candidate_attenuation_db`` is an inherited name, never an EACEG input.
    """
    if not isinstance(current, BinaryCloudSnapshot) or not isinstance(weights, Weights):
        raise ValueError("Current binary snapshot and validated weights required")
    cfg = current.config
    refs = IEEE2019.references(cfg) if references is None else references
    if len(refs) != 2 or not np.isfinite(refs).all() or min(refs) <= 0:
        raise ValueError("Positive finite fixed normalization required")
    prediction = current.predict_one_step()
    coarse = candidates(q, remaining, heading, cfg, IEEE2019)
    first = select_cloud_aware(
        coarse, 2, current, 0.03, references=refs, prediction=prediction, cloud_mode="one_step_prediction"
    )
    r = first
    dense = not first["clear_feasible"].any()
    if dense:
        r = select_cloud_aware(
            candidates(q, remaining, heading, cfg, IEEE2019, dense=True),
            2,
            current,
            0.03,
            references=refs,
            prediction=prediction,
            cloud_mode="one_step_prediction",
        )
    f = r["feasible"]
    clear = r["clear_feasible"]
    h = np.full(len(f), np.nan)
    before = np.nan
    no_region = False
    score = weights.beta * r["E"] / refs[1] + weights.gamma * r["D"] / refs[0]
    if not f.any():
        mode = "NO_FEASIBLE_ACTION"
        eligible = f.copy()
        reason = "No sampled feasible action"
    elif clear.any():
        mode = "NORMAL"
        eligible = clear.copy()
        h[clear] = 0.0
        reason = "Hard predicted-Clear filter, then beta*E/Eref+gamma*D/Dref"
    else:
        eligible = f.copy()
        region = PredictedClearRegion(prediction)
        if region.empty:
            no_region = True
            mode = "NO_CLEAR_REGION"
            reason = "No predicted Clear region; no validated severity/potential; energy-center fallback"
        else:
            mode = "ESCAPE"
            h[f] = region.distances(r["q"][f])
            before = float(region.distances(np.asarray(q, float)[None])[0])
            score = score.copy()
            score[f] += weights.alpha * h[f] / refs[0]
            reason = "All sampled feasible candidates predicted Blocked; weighted h/E/D objective"
    r["S"] = score
    j = fixed_choice(r, 3, eligible)
    assert j is None or (f[j] and (not clear.any() or r["candidate_predicted_blockage"][j] == 0))
    r.update(
        selected=j,
        eligible=eligible,
        eaceg_mode=mode,
        selection_reason=reason,
        dense_search=dense,
        coarse_feasible=int(coarse["feasible"].sum()),
        coarse_clear=int(first["clear_feasible"].sum()),
        d_clear=h,
        d_clear_before=before,
        no_predicted_clear_region=no_region,
        D_ref_m=refs[0],
        E_ref_J=refs[1],
    )
    return r


def run_eaceg(masks, cfg=DEFAULT_CONFIG, weights=Weights(), horizon=3000):
    """Straight constant-velocity slots; Actual labels evaluated after path frozen."""
    masks = np.asarray(masks)
    if (
        type(horizon) is not int
        or horizon < 1
        or masks.ndim != 3
        or len(masks) < horizon + 1
        or not np.isin(masks, [0, 1]).all()
    ):
        raise ValueError("Resolved binary masks through arrival horizon required")
    refs = IEEE2019.references(cfg)
    empty = np.zeros(masks.shape[1:])
    q = np.asarray(cfg.initial_xy, float).copy()
    remaining = cfg.energy_j
    heading = 0.0
    states = [
        dict(q=q.copy(), remaining=remaining, energy=0.0, distance=float(np.linalg.norm(q - cfg.center_xy)))
    ]
    decisions = []
    queries = []
    termination = "HORIZON_REACHED"
    terminal = {}
    for k in range(horizon):
        current = BinaryCloudSnapshot(masks[k], empty, k * cfg.dt_s, cfg)
        queries.append(current.time_s)
        start = perf_counter()
        r = select_eaceg(q, remaining, heading, current, weights, refs)
        j = r["selected"]
        if j is None:
            termination = "NO_FEASIBLE_ACTION"
            terminal = dict(slot=k, remaining_j=float(remaining), feasible=0)
            break
        after = float(r["d_clear"][j])
        energy = float(r["E"][j])
        decisions.append(
            dict(
                selected=int(j),
                current_selected=int(r["candidate_blockage"][j]),
                predicted_selected=int(r["candidate_predicted_blockage"][j]),
                mode=r["eaceg_mode"],
                reason=r["selection_reason"],
                escape=r["eaceg_mode"] == "ESCAPE",
                fallback=r["eaceg_mode"] == "NO_CLEAR_REGION",
                no_clear_region=r["no_predicted_clear_region"],
                dense_search=r["dense_search"],
                coarse_feasible=r["coarse_feasible"],
                coarse_clear=r["coarse_clear"],
                total_proposals=len(r["q"]),
                feasible=int(r["feasible"].sum()),
                predicted_clear=int(r["clear_feasible"].sum()),
                predicted_blocked=int((r["feasible"] & (r["candidate_predicted_blockage"] == 1)).sum()),
                clear_distance_before=r["d_clear_before"],
                clear_distance_after=after,
                score=float(r["S"][j]),
                score_cloud=float(weights.alpha * after / refs[0]) if np.isfinite(after) else np.nan,
                score_energy=weights.beta * energy / refs[1],
                score_center=weights.gamma * float(r["D"][j]) / refs[0],
                min_eligible_score=float(r["S"][r["eligible"]].min()),
                action_velocity=(r["q"][j] - q) / cfg.dt_s,
                D_ref_m=refs[0],
                E_ref_J=refs[1],
                selection_time_s=perf_counter() - start,
            )
        )
        remaining -= energy
        assert remaining >= 0
        q = r["q"][j].copy()
        if r["d"][j] > 1e-10:
            heading = float(r["angle"][j])
        states.append(dict(q=q.copy(), remaining=remaining, energy=energy, distance=float(r["D"][j])))
    a = {key: np.array([r[key] for r in states]) for key in states[0]}
    keys = (
        decisions[0]
        if decisions
        else [
            "selected",
            "current_selected",
            "predicted_selected",
            "mode",
            "reason",
            "escape",
            "fallback",
            "no_clear_region",
            "dense_search",
            "coarse_feasible",
            "coarse_clear",
            "total_proposals",
            "feasible",
            "predicted_clear",
            "predicted_blocked",
            "clear_distance_before",
            "clear_distance_after",
            "score",
            "score_cloud",
            "score_energy",
            "score_center",
            "min_eligible_score",
            "action_velocity",
            "D_ref_m",
            "E_ref_J",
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
    return a, dict(
        algorithm="EACEG",
        weights=asdict(weights),
        termination_reason=termination,
        terminal=terminal,
        decision_query_times=queries,
        actual_evaluated_after_path_frozen=True,
        mission_slots=K,
        energy_profile=asdict(IEEE2019),
        D_ref_m=refs[0],
        E_ref_J=refs[1],
        cloud_mode="one_step_prediction",
        action_energy="dt*P(norm(q_next-q)/dt); straight constant velocity; no LCE",
        fallback="energy-center only; no physically validated severity or Clear target exists",
        distance_method="exact inverse-ray projected rectangle closure, continuous subcell distance",
        source_cell_m=[cfg.side_m / masks.shape[2], cfg.side_m / masks.shape[1]],
        candidate_rule="same coarse98; dense14722 only when no coarse Clear feasible",
        tie_break="score tol1e-10; center-distance tol1e-10; generation index",
    )
