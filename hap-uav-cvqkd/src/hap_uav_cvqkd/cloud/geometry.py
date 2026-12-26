"""Native geometry and legacy mechanical fixtures; IEEE2019 is the study energy model."""

from dataclasses import dataclass, asdict
import numpy as np
from scipy.optimize import minimize_scalar

NAMES = ["Stationary UAV", "Distance-Greedy", "Energy-Greedy", "Energy-Aware Distance Greedy"]


@dataclass(frozen=True)
class DemoConfig:
    side_m: float = 2000.0
    dt_s: float = 1.0
    energy_j: float = 240000.0
    vmax_m_s: float = 35.0
    initial_xy: tuple = (300.0, 400.0)
    center_xy: tuple = (1000.0, 1000.0)
    uav_altitude_m: float = 1000.0
    hap_altitude_m: float = 20000.0
    cloud_screen_altitude_m: float = 2000.0
    wind_x_m_s: float = -5.0
    lambda_energy: float = 1.0
    directions: int = 16


def power(v):
    """Zeng-Xu-Zhang Eq6, TableI physical parameters; acceleration ignored.

    https://arxiv.org/pdf/1804.02238
    W100N,rho1.225,R.5m,Omega400,s.05,d0.3,k.1,delta.012; A=pi R^2.
    Rationalized induced factor avoids subtractive cancellation.
    """
    v = np.asarray(v, dtype=float)
    if not np.isfinite(v).all() or np.any(v < 0):
        raise ValueError("Speed must be finite and nonnegative")
    rho, area = 1.225, np.pi * 0.5**2
    p0 = 0.012 / 8 * rho * 0.05 * area * 400**3 * 0.5**3
    pi = 1.1 * 100**1.5 / np.sqrt(2 * rho * area)
    v0 = np.sqrt(100 / (2 * rho * area))
    x = v * v / (2 * v0 * v0)
    return (
        p0 * (1 + 3 * v * v / 200**2)
        + pi / np.sqrt(np.sqrt(1 + x * x) + x)
        + 0.5 * 0.3 * rho * 0.05 * area * v**3
    )


def minimum_power_speed(config):
    return float(
        minimize_scalar(power, bounds=(0, config.vmax_m_s), method="bounded", options={"xatol": 1e-11}).x
    )


def normalized(values, feasible):
    result = np.full(len(values), np.nan)
    if not np.any(feasible):
        return result
    lo, hi = float(values[feasible].min()), float(values[feasible].max())
    result[feasible] = 0 if hi == lo else (values[feasible] - lo) / (hi - lo)
    return result


def candidates(q, remaining, heading, config, v_me):
    radii = np.unique(np.r_[config.vmax_m_s * np.array([0.25, 0.5, 0.75, 1.0]), v_me]) * config.dt_s
    angles = np.arange(config.directions) * 2 * np.pi / config.directions
    raw = [np.array(q, copy=True)]
    raw.extend(q + r * np.array([np.cos(a), np.sin(a)]) for r in radii for a in angles)
    toward = np.array(config.center_xy) - q
    distance = np.linalg.norm(toward)
    raw.append(
        np.array(config.center_xy)
        if distance <= config.vmax_m_s * config.dt_s
        else q + toward / distance * config.vmax_m_s * config.dt_s
    )
    raw = np.array(raw)
    d = np.linalg.norm(raw - q, axis=1)
    energy = config.dt_s * power(d / config.dt_s)
    D = np.linalg.norm(raw - np.array(config.center_xy), axis=1)
    inside = np.all((raw >= 0) & (raw <= config.side_m), axis=1)
    speed_ok = d <= config.vmax_m_s * config.dt_s + 1e-9
    feasible = inside & speed_ok & (energy <= remaining)
    dn, en = normalized(D, feasible), normalized(energy, feasible)
    score = dn + config.lambda_energy * en
    angle = np.arctan2(raw[:, 1] - q[1], raw[:, 0] - q[0])
    angle[d < 1e-10] = heading
    turn = np.abs(np.arctan2(np.sin(angle - heading), np.cos(angle - heading)))
    return dict(
        q=raw,
        d=d,
        E=energy,
        D=D,
        feasible=feasible,
        inside=inside,
        speed_ok=speed_ok,
        D_norm=dn,
        E_norm=en,
        S=score,
        angle=angle,
        turn=turn,
    )


def choose(record, algorithm):
    f = record["feasible"]
    if algorithm == 0:
        return 0 if f[0] else None
    if not f.any():
        return None
    cost = record[["D", "E", "S"][algorithm - 1]]
    best = cost[f].min()
    ties = np.flatnonzero(f & (np.abs(cost - best) <= 1e-10))
    # Consistent deterministic tie: smallest heading change, then generation index.
    return int(min(ties, key=lambda i: (round(float(record["turn"][i]), 10), int(i))))


def simulate(config=DemoConfig()):
    """Trajectory generation uses current q/energy/heading only, never cloud data."""
    v_me = minimum_power_speed(config)
    missions = []
    for algorithm in range(4):
        q, remaining, heading = np.array(config.initial_xy), config.energy_j, 0.0
        states = [
            dict(
                q=q.copy(),
                remaining=remaining,
                energy=0.0,
                travel=0.0,
                distance=float(np.linalg.norm(q - config.center_xy)),
            )
        ]
        records = []
        for k in range(10000):
            record = candidates(q, remaining, heading, config, v_me)
            selected = choose(record, algorithm)
            record["selected"] = selected
            records.append(record)
            if selected is None:
                break
            target = record["q"][selected].copy()
            energy = float(record["E"][selected])
            remaining -= energy
            if record["d"][selected] > 1e-10:
                heading = float(record["angle"][selected])
            states.append(
                dict(
                    q=target,
                    remaining=remaining,
                    energy=energy,
                    travel=states[-1]["travel"] + float(record["d"][selected]),
                    distance=float(record["D"][selected]),
                )
            )
            q = target
        else:
            raise RuntimeError("Mission bound exceeded")
        missions.append(dict(name=NAMES[algorithm], states=states, records=records))
    return missions, v_me


def cloud_intersection(q, config):
    fraction = (config.cloud_screen_altitude_m - config.uav_altitude_m) / (
        config.hap_altitude_m - config.uav_altitude_m
    )
    return np.asarray(q) + fraction * (np.array(config.center_xy) - q)


def clear_time(q0, q1, k, binary_yx, config, fraction=1.0):
    """Exact segment residence in piecewise-constant frozen-flow cells, seconds."""
    if not 0 <= fraction <= 1:
        raise ValueError("Slot fraction must be in [0,1]")
    if fraction == 0:
        return 0.0
    p0, p1 = cloud_intersection(q0, config), cloud_intersection(q1, config)
    p0[0] -= config.wind_x_m_s * k * config.dt_s
    p1[0] -= config.wind_x_m_s * (k + fraction) * config.dt_s
    cuts = [0.0, 1.0]
    for axis in range(2):
        diff = p1[axis] - p0[axis]
        if abs(diff) > 1e-12:
            edges = (
                np.arange(np.floor(min(p0[axis], p1[axis]) / 40) + 1, np.ceil(max(p0[axis], p1[axis]) / 40))
                * 40
            )
            cuts.extend(((edges - p0[axis]) / diff).tolist())
    cuts = np.unique(np.clip(cuts, 0, 1))
    total = 0.0
    for a, b in zip(cuts[:-1], cuts[1:]):
        p = p0 + (a + b) / 2 * (p1 - p0)
        ix, iy = np.floor(p / 40).astype(int)
        if not (0 <= iy < binary_yx.shape[0] and 0 <= ix < binary_yx.shape[1]):
            raise ValueError("Cloud sample outside saved domain; no wrapping")
        if binary_yx[iy, ix] == 0:
            total += (b - a) * config.dt_s * fraction
    return float(total)


def evaluate_communication(missions, binary_yx, config):
    """Post-trajectory binary gate only; no finite-size key calculation."""
    for mission in missions:
        total = 0.0
        mission["states"][0]["clear_total"] = 0.0
        for k, (s0, s1) in enumerate(zip(mission["states"][:-1], mission["states"][1:])):
            duration = clear_time(s0["q"], s1["q"], k, binary_yx, config)
            s1["clear_slot"] = duration
            total += duration
            s1["clear_total"] = total
        states = mission["states"]
        mission["summary"] = dict(
            name=mission["name"],
            operational_time_s=(len(states) - 1) * config.dt_s,
            energy_used_j=config.energy_j - states[-1]["remaining"],
            remaining_j=states[-1]["remaining"],
            distance_traveled_m=states[-1]["travel"],
            unblocked_time_s=total,
            average_distance_to_center_m=float(np.mean([s["distance"] for s in states[1:]])),
            final_xy=states[-1]["q"].tolist(),
        )


def configuration_dict(config):
    return dict(
        **asdict(config),
        power_model_source="https://arxiv.org/pdf/1804.02238",
        action_energy="E_min within the restricted straight constant-speed action: dt*P(d/dt)",
        restriction="No acceleration/turn energy, takeoff/landing or global speed-profile minimization",
        tie_break="Minimum primary cost; smallest heading change; generation index",
        link_gate="Illustrative A>=0.1dB binary screen at2000m, exact in-cell segment residence",
        finite_size_evaluation="NOT_IMPLEMENTED_NOT_RUN",
        selection_uses_cloud=False,
    )
