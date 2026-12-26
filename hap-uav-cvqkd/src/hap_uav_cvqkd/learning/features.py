"""Causal vector features, original EACEG references and advection-only forecasts."""

from dataclasses import dataclass, field
from time import perf_counter_ns
import numpy as np
from hap_uav_cvqkd.planning import eaceg as eaceg_proposed
from hap_uav_cvqkd.planning.baselines import IEEE2019
from hap_uav_cvqkd.planning.regions import PredictedClearRegion
from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot
from hap_uav_cvqkd.cloud.geometry import cloud_intersection
from hap_uav_cvqkd.learning.base_features import Observation, FEATURES as BASE_FEATURES, extract

EXTRA_FEATURES = (
    "candidate_boundary_fraction",
    "energy_above_feasible_min_fraction",
    "energy_relative_EACEG_fraction",
    "center_distance_change_fraction",
    "EACEG_score",
    "EACEG_preference_rank_fraction",
    "is_EACEG_action",
    "is_min_energy_action",
    "is_hover",
    "original_EACEG_eligible",
    "forecast_Clear_fraction",
    "forecast_initial_Clear_run_fraction",
)
FEATURES = tuple(BASE_FEATURES) + EXTRA_FEATURES


@dataclass
class Context:
    observation: Observation
    current: BinaryCloudSnapshot
    references: tuple
    record: dict
    prediction: object
    baseline_index: int | None
    timing_ns: dict = field(default_factory=dict)
    cache: dict = field(default_factory=dict)


def context(observation, current, references=None, *, instrument=False):
    observation.validate(current.config, 3000)
    if not isinstance(current, BinaryCloudSnapshot):
        raise TypeError("Current snapshot only")
    refs = IEEE2019.references(current.config) if references is None else references
    start = perf_counter_ns()
    record = eaceg_proposed.select_eaceg(
        observation.q, observation.remaining_j, observation.heading_rad, current, refs
    )
    record["canonical_id"] = np.arange(len(record["q"]), dtype=np.int64)
    timing = {"original_EACEG_context_ns": perf_counter_ns() - start} if instrument else {}
    return Context(observation, current, refs, record, current.predict_one_step(), record["selected"], timing)


def admissible(ctx, policy):
    if policy not in [1, 2]:
        raise ValueError("Candidate policy must be1 or2")
    return np.flatnonzero(ctx.record["eligible"] if policy == 1 else ctx.record["feasible"])


def forecast(ctx, ids, horizon):
    """Hold each candidate q fixed; translate CURRENT mask at h=1..H only.

    No future Gaussian innovation, future observation, UAV rollout or MPC.
    This is a short-horizon advection approximation, not predicted probability.
    """
    if horizon not in [1, 3, 5, 10]:
        raise ValueError("Supported forecast horizon1/3/5/10")
    cfg = ctx.current.config
    mask = ctx.current.mask
    q = ctx.record["q"][ids]
    ray = cloud_intersection(q, cfg)
    count = np.zeros(len(ids))
    run = count.copy()
    alive = np.ones(len(ids), bool)
    for step in range(1, horizon + 1):
        ref = (ray - np.array([cfg.wind_x_m_s * cfg.dt_s * step, 0.0])) % cfg.side_m
        ix = np.floor(ref[:, 0] / (cfg.side_m / mask.shape[1])).astype(int)
        iy = np.floor(ref[:, 1] / (cfg.side_m / mask.shape[0])).astype(int)
        clear = mask[iy, ix] == 0
        if step == 1:
            np.testing.assert_array_equal(
                ~clear, ctx.record["candidate_predicted_blockage"][ids].astype(bool)
            )
        count += clear
        alive &= clear
        run += alive
    return count / horizon, run / horizon


def _base(ctx, ids):
    key = ids.tobytes()
    if key in ctx.cache:
        return ctx.cache[key]
    record = ctx.record
    h = record["d_clear"].copy()
    no_region = record["no_predicted_clear_region"]
    missing = ids[~np.isfinite(h[ids])]
    if len(missing) and not no_region:
        region = PredictedClearRegion(ctx.prediction)
        assert not region.empty
        h[missing] = region.distances(record["q"][missing])
    adapted = dict(record, eligible=record["feasible"])
    x = extract(ctx.observation, ctx.current, ctx.prediction, adapted, ids, h, no_region, ctx.references)
    ctx.cache[key] = x
    return x


def feature_matrix(ctx, ids, *, horizon=1, schema="compact"):
    ids = np.asarray(ids, dtype=np.int64)
    if not len(ids) or not ctx.record["feasible"][ids].all():
        raise ValueError("Nonempty physical action set required")
    base = _base(ctx, ids)
    if schema == "original":
        return base
    if schema != "compact":
        raise ValueError("Unknown feature schema")
    r = ctx.record
    cfg = ctx.current.config
    o = ctx.observation
    ea = ctx.baseline_index
    if ea is None:
        raise ValueError("No EACEG reference action")
    if "preference_rank" not in ctx.cache:
        physical = np.flatnonzero(r["feasible"])
        order = physical[
            np.lexsort(
                (r["canonical_id"][physical], r["D"][physical], r["S"][physical], ~r["eligible"][physical])
            )
        ]
        order = np.r_[ea, order[order != ea]]
        ranks = np.zeros(len(r["q"]))
        ranks[order] = np.arange(len(order)) / max(1, len(order) - 1)
        ctx.cache["preference_rank"] = ranks
    minimum = float(np.min(r["E"][r["feasible"]]))
    boundary = np.minimum(r["q"][ids], cfg.side_m - r["q"][ids]).min(axis=1)
    fraction, run = forecast(ctx, ids, horizon)
    extra = np.column_stack(
        (
            boundary / cfg.side_m,
            (r["E"][ids] - minimum) / ctx.references[1],
            (r["E"][ids] - r["E"][ea]) / ctx.references[1],
            (r["D"][ids] - np.linalg.norm(o.q - cfg.center_xy)) / (cfg.vmax_m_s * cfg.dt_s),
            r["S"][ids],
            ctx.cache["preference_rank"][ids],
            ids == ea,
            abs(r["E"][ids] - minimum) <= 1e-10,
            r["d"][ids] <= 1e-10,
            r["eligible"][ids],
            fraction,
            run,
        )
    )
    result = np.column_stack((base, extra)).astype(np.float32)
    assert result.shape == (len(ids), len(FEATURES))
    assert np.isfinite(result[:, 20:]).all()
    return result
