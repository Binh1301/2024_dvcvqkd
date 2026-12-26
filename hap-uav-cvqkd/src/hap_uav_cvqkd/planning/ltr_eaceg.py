"""Frozen native rank-score/tie/hybrid rules; V1 deployment uses H1/policy1."""

from time import perf_counter_ns
import numpy as np
from hap_uav_cvqkd.learning.features import context, admissible, feature_matrix, forecast


def preference(ctx, ids):
    """Original admissibility, EACEG score, center, canonical generation ID."""
    r = ctx.record
    ids = np.asarray(ids, dtype=np.int64)
    legal = ids[r["eligible"][ids]]
    if len(legal):
        ids = legal
    ids = ids[abs(r["S"][ids] - np.min(r["S"][ids])) <= 1e-10]
    ids = ids[abs(r["D"][ids] - np.min(r["D"][ids])) <= 1e-10]
    return int(ids[np.argmin(r["canonical_id"][ids])])


def highest(ctx, ids, scores):
    scores = np.asarray(scores, float)
    if scores.shape != (len(ids),) or not np.isfinite(scores).all():
        raise ValueError("Invalid rank scores")
    tied = ids[abs(scores - scores.max()) <= 1e-10]
    return preference(ctx, tied), len(tied)


def margin_choice(ai, baseline, ids, scores, threshold):
    if not (0 <= threshold <= np.inf):
        raise ValueError("Nonnegative override threshold required")
    margin = float(scores[np.flatnonzero(ids == ai)[0]] - scores[np.flatnonzero(ids == baseline)[0]])
    return (ai if margin > threshold else baseline), margin


def select(
    observation,
    current,
    model,
    *,
    kind="hybrid",
    policy=1,
    horizon=1,
    schema="compact",
    threshold=0.0,
    references=None,
    instrument=False,
    return_features=False,
):
    ctx = context(observation, current, references, instrument=instrument)
    r = ctx.record
    ids = admissible(ctx, policy)
    result = dict(
        r,
        context=ctx,
        baseline_index=ctx.baseline_index,
        candidate_policy=policy,
        prediction_horizon=horizon,
        feature_schema=schema,
        AI_override=False,
        rank_margin=0.0,
        top_score_ties=0,
    )
    if not len(ids):
        result.update(selected=None, AI_index=None, rank_scores=np.empty(0), score_indices=ids)
        return result
    if kind == "ea":
        result.update(
            selected=ctx.baseline_index,
            AI_index=ctx.baseline_index,
            rank_scores=np.empty(0),
            score_indices=ids,
        )
        return result
    timings = ctx.timing_ns
    start = perf_counter_ns()
    if kind == "forecast":
        scores = forecast(ctx, ids, horizon)[0]
        x = None
    else:
        if model is None:
            raise ValueError("A frozen model is required")
        x = feature_matrix(ctx, ids, horizon=horizon, schema=schema)
        if instrument:
            timings["features_ns"] = perf_counter_ns() - start
        start = perf_counter_ns()
        scores = np.asarray(model.predict(x), float)
        if instrument:
            timings["batch_inference_ns"] = perf_counter_ns() - start
    start = perf_counter_ns()
    ai, ties = highest(ctx, ids, scores)
    selected = ai
    margin = 0.0
    if instrument:
        timings["ranking_ns"] = perf_counter_ns() - start
    if kind == "hybrid":
        start = perf_counter_ns()
        selected, margin = margin_choice(ai, ctx.baseline_index, ids, scores, threshold)
        if instrument:
            timings["hybrid_margin_fallback_ns"] = perf_counter_ns() - start
    elif kind not in ["rank", "forecast", "reg_tie"]:
        raise ValueError("Unknown planner kind")
    assert r["feasible"][selected]
    assert policy == 2 or not r["clear_feasible"].any() or r["candidate_predicted_blockage"][selected] == 0
    result.update(
        selected=selected,
        AI_index=ai,
        AI_override=selected != ctx.baseline_index,
        rank_margin=margin,
        top_score_ties=ties,
        rank_scores=scores,
        score_indices=ids,
        timing_ns=timings,
    )
    if return_features:
        result["feature_matrix"] = x
    return result
