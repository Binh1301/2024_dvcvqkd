"""Native current-mask prediction/filter and preserved information-mode fixtures."""

from dataclasses import dataclass
from time import perf_counter
import numpy as np
from .geometry import (
    DemoConfig,
    choose,
    normalized,
    minimum_power_speed,
    cloud_intersection,
    candidates,
    power,
)

NAMES = [
    "Stationary",
    "Cloud-Aware Distance Greedy",
    "Cloud-Aware Energy Greedy",
    "Cloud-Aware Energy-Distance Greedy",
]


FIVE_NAMES = NAMES + ["Adaptive Energy-Aware Greedy"]


CLOUD_MODES = ("current_state", "one_step_prediction", "offline_perfect_foresight")


def resolve_cloud_mode(cloud_mode=None, one_step_prediction=False):
    mode = (
        cloud_mode
        if cloud_mode is not None
        else ("one_step_prediction" if one_step_prediction else "current_state")
    )
    if mode not in CLOUD_MODES or (one_step_prediction and mode != "one_step_prediction"):
        raise ValueError("Invalid or conflicting cloud information mode")
    return mode


@dataclass(frozen=True)
class FiveGreedyProtocol:
    mission_slots: int = 1000
    lambda_edg: float = 1.0
    lambda0: float = 1.0

    def __post_init__(self):
        if type(self.mission_slots) is not int or self.mission_slots < 1:
            raise ValueError("Positive integer mission_slots required")
        if not all(np.isfinite(v) and v >= 0 for v in (self.lambda_edg, self.lambda0)):
            raise ValueError("Finite nonnegative lambda values required")


def adaptive_lambda(remaining, budget, lambda0=1.0):
    if (
        not all(np.isfinite(v) for v in (remaining, budget, lambda0))
        or budget <= 0
        or remaining < 0
        or remaining > budget
        or lambda0 < 0
    ):
        raise ValueError("Invalid remaining energy, budget or lambda0")
    return float(min(10.0, lambda0 / max(remaining / budget, 0.1)))


def fixed_references(config):
    """Current rotary-wing curve has a single interior minimum on [0,vmax].

    Endpoint maximum is checked numerically, not an interval certification.
    Fail closed if the inherited physical curve no longer has this property.
    """
    endpoint_max = float(max(power(0.0), power(config.vmax_m_s)))
    if np.max(power(np.linspace(0, config.vmax_m_s, 10001))) > endpoint_max * (1 + 1e-12):
        raise ValueError("Power curve changed: recompute the global energy reference")
    return float(np.sqrt(2) * config.side_m), config.dt_s * endpoint_max


def fixed_choice(record, algorithm, feasible):
    """Shared tolerance 1e-10: objective, center distance, generation index."""
    if algorithm == 0:
        return 0 if feasible[0] else None
    ids = np.flatnonzero(feasible)
    if not len(ids):
        return None
    cost = record["D" if algorithm == 1 else "E" if algorithm == 2 else "S"]
    ids = ids[np.abs(cost[ids] - cost[ids].min()) <= 1e-10]
    ids = ids[np.abs(record["D"][ids] - record["D"][ids].min()) <= 1e-10]
    return int(ids.min())


class CloudSnapshot:
    """One current map only; callers cannot request another time through this object."""

    def __init__(self, attenuation, time_s, config):
        self.attenuation = attenuation
        self.time_s = float(time_s)
        self.config = config

    def sample(self, q):
        q = np.asarray(q, dtype=float)
        if q.ndim != 2 or q.shape[1] != 2 or not np.isfinite(q).all():
            raise ValueError("Expected finite Nx2 positions")
        if np.any(q < 0) or np.any(q > self.config.side_m):
            raise ValueError("Only in-domain candidates can be sampled")
        reference = cloud_intersection(q, self.config).copy()
        reference[:, 0] -= self.config.wind_x_m_s * self.time_s
        indices = np.floor(reference / 40).astype(int)
        ix, iy = indices.T
        if (
            np.any(ix < 0)
            or np.any(ix >= self.attenuation.shape[1])
            or np.any(iy < 0)
            or np.any(iy >= self.attenuation.shape[0])
        ):
            raise ValueError("Outside saved cloud; no wrapping, extrapolation or unknown-cell substitution")
        return self.attenuation[iy, ix]


class SavedCloud:
    def __init__(self, attenuation, config):
        a = np.asarray(attenuation)
        if a.ndim != 2 or a.shape[0] != 50 or a.shape[1] < 50 or not np.isfinite(a).all() or np.any(a < 0):
            raise ValueError("Expected resolved nonnegative attenuation on the saved 40m grid")
        self.attenuation = a
        self.config = config
        self.requested_times = []

    def snapshot(self, time_s):
        if not np.isfinite(time_s) or time_s < 0:
            raise ValueError("Invalid map time")
        self.requested_times.append(float(time_s))
        return CloudSnapshot(self.attenuation, time_s, self.config)


class BinaryCloudSnapshot:
    """Already evolved map at t_k: sample ray intersection, without a second wind shift."""

    def __init__(self, mask, attenuation, time_s, config):
        self.mask, self.attenuation = mask, attenuation
        self.time_s, self.config = float(time_s), config

    def indices(self, q):
        q = np.asarray(q, dtype=float)
        if q.ndim != 2 or q.shape[1] != 2 or not np.isfinite(q).all():
            raise ValueError("Expected finite Nx2 positions")
        if np.any(q < 0) or np.any(q > self.config.side_m):
            raise ValueError("Candidate outside operating area")
        p = cloud_intersection(q, self.config)
        ny, nx = self.mask.shape
        if np.any(p < 0) or np.any(p > self.config.side_m):
            raise ValueError("Ray intersection outside cloud grid")
        ix = np.minimum(np.floor(p[:, 0] / (self.config.side_m / nx)).astype(int), nx - 1)
        iy = np.minimum(np.floor(p[:, 1] / (self.config.side_m / ny)).astype(int), ny - 1)
        return iy, ix

    def sample_blockage(self, q):
        return self.mask[self.indices(q)]

    def sample(self, q):
        return self.attenuation[self.indices(q)]

    def predict_one_step(self):
        return AdvectedBinarySnapshot(self)


class AdvectedBinarySnapshot:
    """Rigid one-slot translation of the current piecewise-constant periodic mask.

    Evaluate M_k(p-v*dt) directly: no rounded pixels, interpolated labels,
    rethresholding, future Gaussian innovation or resampled raster.
    """

    def __init__(self, current):
        self.mask = current.mask
        self.config = current.config
        self.source_time_s = current.time_s
        self.horizon_s = current.config.dt_s
        self.time_s = current.time_s + self.horizon_s
        self.displacement_m = (current.config.wind_x_m_s * self.horizon_s, 0.0)
        self.displacement_cells = (self.displacement_m[0] / (self.config.side_m / self.mask.shape[1]), 0.0)

    def sample_blockage(self, q):
        q = np.asarray(q, dtype=float)
        if (
            q.ndim != 2
            or q.shape[1] != 2
            or not np.isfinite(q).all()
            or np.any(q < 0)
            or np.any(q > self.config.side_m)
        ):
            raise ValueError("Finite in-domain Nx2 candidate positions required")
        p = cloud_intersection(q, self.config)
        reference = (p - np.asarray(self.displacement_m)) % self.config.side_m
        iy = np.floor(reference[:, 1] / (self.config.side_m / self.mask.shape[0])).astype(int)
        ix = np.floor(reference[:, 0] / (self.config.side_m / self.mask.shape[1])).astype(int)
        return self.mask[iy, ix]


class BinaryCloudSequence:
    """Shared saved realization; every requested frame is explicitly logged."""

    def __init__(self, masks, attenuation, config):
        masks, attenuation = np.asarray(masks), np.asarray(attenuation)
        if masks.ndim != 3 or masks.shape != attenuation.shape or not np.isin(masks, [0, 1]).all():
            raise ValueError("Resolved binary masks and attenuation must have equal [t,y,x] shapes")
        if not np.isfinite(attenuation).all() or np.any(attenuation < 0):
            raise ValueError("Invalid continuous attenuation")
        self.masks, self.attenuation, self.config = masks, attenuation, config
        self.requested_times = []

    def snapshot(self, time_s):
        if not np.isfinite(time_s):
            raise ValueError("Finite snapshot time required")
        k = round(time_s / self.config.dt_s)
        if (
            not np.isfinite(time_s)
            or not np.isclose(k * self.config.dt_s, time_s, rtol=0, atol=1e-9)
            or not 0 <= k < len(self.masks)
        ):
            raise ValueError("Requested time outside saved slot-aligned sequence")
        self.requested_times.append(float(time_s))
        return BinaryCloudSnapshot(self.masks[k], self.attenuation[k], time_s, self.config)


def select_cloud_aware(
    record,
    algorithm,
    snapshot,
    lambda_energy=1.0,
    *,
    references=None,
    prediction=None,
    cloud_mode=None,
    arrival_snapshot=None,
):
    """Shared filter; actual future snapshots require explicit offline mode."""
    if (
        algorithm not in range(5 if references is not None else 4)
        or not np.isfinite(lambda_energy)
        or lambda_energy < 0
    ):
        raise ValueError("Invalid algorithm or lambda")
    cloud_mode = resolve_cloud_mode(cloud_mode, prediction is not None)
    if cloud_mode != "offline_perfect_foresight" and arrival_snapshot is not None:
        raise ValueError("Actual arrival maps are restricted to offline mode")
    if cloud_mode == "one_step_prediction" and prediction is None:
        raise ValueError("Predictive mode requires a current-mask forecast")
    if cloud_mode == "offline_perfect_foresight":
        if (
            not isinstance(snapshot, BinaryCloudSnapshot)
            or not isinstance(arrival_snapshot, BinaryCloudSnapshot)
            or arrival_snapshot.config != snapshot.config
            or arrival_snapshot.time_s != snapshot.time_s + snapshot.config.dt_s
        ):
            raise ValueError("Offline mode requires exactly the actual next-slot snapshot")
    r = dict(record)
    feasible = r["feasible"]
    blockage = np.full(len(feasible), 255, dtype=np.uint8)
    attenuation = np.full(len(feasible), np.nan)
    if feasible.any():
        observed = np.asarray(snapshot.sample(r["q"][feasible]), dtype=float)
        if (
            observed.shape != (int(feasible.sum()),)
            or not np.isfinite(observed).all()
            or np.any(observed < 0)
        ):
            raise ValueError("Unresolved/invalid current cloud samples cannot be treated as clear")
        attenuation[feasible] = observed
        if hasattr(snapshot, "sample_blockage"):
            observed_mask = np.asarray(snapshot.sample_blockage(r["q"][feasible]))
            if observed_mask.shape != observed.shape or not np.isin(observed_mask, [0, 1]).all():
                raise ValueError("Unresolved binary cloud mask")
            blockage[feasible] = observed_mask.astype(np.uint8)
        else:
            # Historical attenuation-gate reproduction only; new experiments pass binary snapshots.
            blockage[feasible] = (attenuation[feasible] >= 0.1).astype(np.uint8)
    selection_blockage = blockage
    if prediction is not None:
        if (
            not isinstance(prediction, AdvectedBinarySnapshot)
            or not isinstance(snapshot, BinaryCloudSnapshot)
            or prediction.mask is not snapshot.mask
            or prediction.config != snapshot.config
            or prediction.source_time_s != snapshot.time_s
            or prediction.horizon_s != snapshot.config.dt_s
            or prediction.time_s != snapshot.time_s + snapshot.config.dt_s
        ):
            raise ValueError("Prediction must be exactly one translation of this current snapshot")
        predicted = np.full(len(feasible), 255, dtype=np.uint8)
        if feasible.any():
            values = np.asarray(prediction.sample_blockage(r["q"][feasible]))
            if values.shape != (int(feasible.sum()),) or not np.isin(values, [0, 1]).all():
                raise ValueError("Unresolved predicted binary mask")
            predicted[feasible] = values.astype(np.uint8)
        selection_blockage = predicted
        r.update(candidate_predicted_blockage=predicted, current_clear_feasible=feasible & (blockage == 0))
    if cloud_mode == "offline_perfect_foresight":
        arrival_blockage = np.full(len(feasible), 255, dtype=np.uint8)
        if feasible.any():
            values = np.asarray(arrival_snapshot.sample_blockage(r["q"][feasible]))
            if values.shape != (int(feasible.sum()),) or not np.isin(values, [0, 1]).all():
                raise ValueError("Unresolved actual arrival mask")
            arrival_blockage[feasible] = values.astype(np.uint8)
        selection_blockage = arrival_blockage
        r.update(
            candidate_arrival_blockage=arrival_blockage, current_clear_feasible=feasible & (blockage == 0)
        )
    r.update(candidate_decision_blockage=selection_blockage, cloud_mode=cloud_mode)
    clear = feasible & (selection_blockage == 0)
    if algorithm == 0:
        eligible = np.zeros_like(feasible)
        eligible[0] = feasible[0]
        mode = "STATIONARY_BASELINE" if eligible.any() else "NO_FEASIBLE_HOVER"
    elif clear.any():
        eligible, mode = clear.copy(), "CLEAR_ONLY"
    else:
        eligible, mode = feasible.copy(), "FALLBACK_ALL" if feasible.any() else "NO_FEASIBLE"
    if references is None:
        unrestricted = choose(
            dict(r, S=normalized(r["D"], feasible) + lambda_energy * normalized(r["E"], feasible)), algorithm
        )
    else:
        dref, eref = references
        if not all(np.isfinite(v) and v > 0 for v in references):
            raise ValueError("Positive finite fixed references required")
        r.update(D_norm=r["D"] / dref, E_norm=r["E"] / eref)
        r["S"] = r["D_norm"] + lambda_energy * r["E_norm"]
        unrestricted = fixed_choice(r, algorithm, feasible)
    r.update(
        eligible=eligible,
        clear_feasible=clear,
        candidate_blockage=blockage,
        candidate_attenuation_db=attenuation,
        selection_mode=mode,
        unconstrained_selected=unrestricted,
    )
    if references is None:
        r["D_norm"] = normalized(r["D"], eligible)
        r["E_norm"] = normalized(r["E"], eligible)
        r["S"] = r["D_norm"] + lambda_energy * r["E_norm"]
        r["selected"] = choose(dict(r, feasible=eligible), algorithm)
    else:
        r["selected"] = fixed_choice(r, algorithm, eligible)
    j = r["selected"]
    if algorithm and j is not None and clear.any():
        assert selection_blockage[j] == 0, "Clear-first invariant violated"
    r["cloud_changed_choice"] = bool(
        algorithm
        and j is not None
        and unrestricted is not None
        and selection_blockage[unrestricted] == 1
        and selection_blockage[j] == 0
    )
    return r


def simulate_five_greedy(
    cloud,
    config=DemoConfig(),
    protocol=FiveGreedyProtocol(),
    algorithms=tuple(range(5)),
    *,
    one_step_prediction=False,
    cloud_mode=None,
):
    """Move during [t_k,t_(k+1)]; offline may query only the actual next frame.

    Each action uses constant speed and dt*P(speed), as specified for this audit.
    The historical LCE runner above/below remains separately reproducible.
    """
    if not isinstance(cloud, BinaryCloudSequence):
        raise ValueError("Five-policy audit requires explicit saved binary masks")
    cloud_mode = resolve_cloud_mode(cloud_mode, one_step_prediction)
    if not all(
        np.isfinite(v) and v > 0 for v in (config.energy_j, config.dt_s, config.vmax_m_s, config.side_m)
    ):
        raise ValueError("Invalid system configuration")
    initial = np.asarray(config.initial_xy, dtype=float)
    center = np.asarray(config.center_xy, dtype=float)
    if any(
        p.shape != (2,) or not np.isfinite(p).all() or np.any(p < 0) or np.any(p > config.side_m)
        for p in (initial, center)
    ):
        raise ValueError("Invalid initial or center position")
    if cloud.config != config or protocol.mission_slots >= len(cloud.masks):
        raise ValueError("Cloud/config mismatch or insufficient mission horizon")
    if not algorithms or any(a not in range(5) for a in algorithms):
        raise ValueError("Invalid policy IDs")
    refs, v_me = fixed_references(config), minimum_power_speed(config)
    missions = []
    for algorithm in algorithms:
        started = perf_counter()
        q, remaining, heading = initial.copy(), config.energy_j, 0.0
        states = [
            dict(
                q=q.copy(),
                remaining=remaining,
                energy=0.0,
                travel=0.0,
                distance=float(np.linalg.norm(q - center)),
            )
        ]
        records = []
        termination = "HORIZON_REACHED"
        for k in range(protocol.mission_slots):
            weight = (
                adaptive_lambda(remaining, config.energy_j, protocol.lambda0)
                if algorithm == 4
                else protocol.lambda_edg
            )
            r = candidates(q, remaining, heading, config, v_me)
            current = cloud.snapshot(k * config.dt_s)
            prediction = current.predict_one_step() if cloud_mode == "one_step_prediction" else None
            arrival = (
                cloud.snapshot((k + 1) * config.dt_s) if cloud_mode == "offline_perfect_foresight" else None
            )
            r = select_cloud_aware(
                r,
                algorithm,
                current,
                weight,
                references=refs,
                prediction=prediction,
                cloud_mode=cloud_mode,
                arrival_snapshot=arrival,
            )
            r.update(
                lambda_energy=weight, rho=remaining / config.energy_j, decision_slot=k, arrival_slot=k + 1
            )
            records.append(r)
            j = r["selected"]
            if j is None:
                termination = "NO_FEASIBLE_HOVER" if algorithm == 0 else "NO_FEASIBLE_ACTION"
                break
            energy = float(r["E"][j])
            remaining -= energy
            assert remaining >= 0
            q = r["q"][j].copy()
            if r["d"][j] > 1e-10:
                heading = float(r["angle"][j])
            states.append(
                dict(
                    q=q.copy(),
                    remaining=remaining,
                    energy=energy,
                    travel=states[-1]["travel"] + float(r["d"][j]),
                    distance=float(r["D"][j]),
                )
            )
        missions.append(
            dict(
                name=FIVE_NAMES[algorithm],
                algorithm_id=algorithm,
                states=states,
                records=records,
                termination_reason=termination,
                cloud_mode=cloud_mode,
                computation_s=perf_counter() - started,
            )
        )
    return missions


def finish_five_greedy(missions, cloud, config):
    """Post-process actual M(t_j,q_j), j>=1; endpoint-slot proxy, not continuous service."""
    finish_binary_communication(missions, cloud, config)
    for mission in missions:
        states, records = mission["states"], mission["records"]
        K = len(states) - 1
        actions = records[:K]
        selected_clear = [k for k, r in enumerate(actions) if r["candidate_blockage"][r["selected"]] == 0]
        changed = sum(states[k + 1]["actual_link_blocked"] for k in selected_clear)
        summary = mission["summary"]
        summary.update(
            active_slots=K,
            mission_duration_s=K * config.dt_s,
            average_speed_m_s=states[-1]["travel"] / (K * config.dt_s) if K else None,
            actual_clear_ratio=summary["clear_slots"] / K if K else None,
            mean_slot_energy_j=summary["energy_used_j"] / K if K else None,
            selected_clear_count=len(selected_clear),
            clear_to_actual_blocked_count=changed,
            p_actual_blocked_given_selected_clear=changed / len(selected_clear) if selected_clear else None,
            termination_reason=mission["termination_reason"],
            lambda_mean=float(np.mean([r["lambda_energy"] for r in actions]))
            if K and mission["algorithm_id"] == 4
            else None,
            lambda_max=float(max(r["lambda_energy"] for r in actions))
            if K and mission["algorithm_id"] == 4
            else None,
        )
        if records and "candidate_predicted_blockage" in records[0]:
            predicted_clear = [
                k for k, r in enumerate(actions) if r["candidate_predicted_blockage"][r["selected"]] == 0
            ]
            false_clear = sum(states[k + 1]["actual_link_blocked"] for k in predicted_clear)
            correct = sum(
                int(r["candidate_predicted_blockage"][r["selected"]]) == states[k + 1]["actual_link_blocked"]
                for k, r in enumerate(actions)
            )
            summary.update(
                predicted_clear_count=len(predicted_clear),
                predicted_clear_actual_blocked_count=false_clear,
                p_actual_blocked_given_predicted_clear=false_clear / len(predicted_clear)
                if predicted_clear
                else None,
                prediction_accuracy=correct / K if K else None,
            )
        decision_clear = [
            k for k, r in enumerate(actions) if r["candidate_decision_blockage"][r["selected"]] == 0
        ]
        decision_errors = sum(states[k + 1]["actual_link_blocked"] for k in decision_clear)
        if mission["cloud_mode"] == "offline_perfect_foresight":
            assert decision_errors == 0, "Actual-next-frame endpoint mismatch"
        summary.update(
            cloud_mode=mission["cloud_mode"],
            computation_s=mission["computation_s"],
            decision_clear_count=len(decision_clear),
            decision_clear_actual_blocked=decision_errors,
            fallback_events=sum(r["selection_mode"] == "FALLBACK_ALL" for r in actions),
            all_feasible_blocked_events=sum(
                bool(r["feasible"].any() and not r["clear_feasible"].any()) for r in actions
            ),
            cloud_filter_changed_events=sum(r["cloud_changed_choice"] for r in actions),
        )


def finish_binary_communication(missions, cloud, config, signals_per_slot=None):
    """Post-move endpoint gate at t_(k+1), under an explicit one-slot sampling model."""
    if signals_per_slot is not None and (type(signals_per_slot) is not int or signals_per_slot <= 0):
        raise ValueError("Positive integer signals_per_slot required, or None when unknown")
    for mission in missions:
        total, blocked_slots = 0.0, 0
        for k, state in enumerate(mission["states"]):
            snapshot = cloud.snapshot(k * config.dt_s)
            blocked = int(snapshot.sample_blockage(np.array([state["q"]]))[0])
            clear = 1 - blocked
            if k:
                blocked_slots += blocked
                total += clear * config.dt_s
            state.update(
                actual_link_blocked=blocked,
                qkd_available=clear,
                clear_slot=clear * config.dt_s if k else 0.0,
                clear_total=total,
                valid_signals=0 if blocked or k == 0 else signals_per_slot,
                data_collection_allowed=bool(clear and k > 0),
            )
        states = mission["states"]
        last = states[-1]
        K = len(states) - 1
        mission["summary"] = dict(
            name=mission["name"],
            operational_time_s=K * config.dt_s,
            slots=K,
            energy_used_j=config.energy_j - last["remaining"],
            remaining_j=last["remaining"],
            travel_m=last["travel"],
            mean_center_distance_m=float(np.mean([s["distance"] for s in states[1:]])) if K else None,
            blocked_slots=blocked_slots,
            clear_slots=K - blocked_slots,
            blockage_ratio=blocked_slots / K if K else None,
            unblocked_time_s=total,
            valid_signals=(K - blocked_slots) * signals_per_slot
            if signals_per_slot is not None
            else (0 if K == blocked_slots else None),
            final_xy=last["q"].tolist(),
        )
