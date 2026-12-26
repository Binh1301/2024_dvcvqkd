"""Within-state relevance, query alignment and comparable action metrics."""

from collections import defaultdict
import numpy as np


def tolerance_from_training(records):
    q = np.array([float(r["Q_bits"]) for r in records])
    baseline = np.array([float(r["Q_EACEG_bits"]) for r in records])
    if not len(q) or not np.isfinite(q).all() or (q < 0).any():
        raise ValueError("Invalid training labels")
    floor = max(1.0, float(np.spacing(np.float32(q.max()))))
    ratio = np.divide(abs(q - baseline), abs(baseline), out=np.zeros_like(q), where=abs(baseline) > 1.0)
    positive = ratio[ratio > 0]
    return dict(
        absolute_bits=floor,
        relative=max(1e-7, float(np.percentile(positive, 10))) if len(positive) else 1e-7,
        source="training only; numeric floor and10th percentile nonzero relative advantage; not a confidence bound",
    )


def relevance(q, baseline, strategy, tolerance):
    q = np.asarray(q, float)
    tau = max(float(tolerance["absolute_bits"]), float(tolerance["relative"]) * abs(baseline))
    if strategy == "B":
        advantage = q - baseline
        return np.select(
            [advantage < -3 * tau, advantage < -tau, advantage <= tau, advantage <= 3 * tau],
            [0, 1, 2, 3],
            default=4,
        ).astype(np.int32)
    if strategy != "A":
        raise ValueError("Relevance strategy must be A or B")
    order = np.argsort(q, kind="stable")
    labels = np.zeros(len(q), np.int32)
    grade = 0
    anchor = q[order[0]]
    for i in order:
        if q[i] > anchor + tau:
            grade += 1
            anchor = q[i]
        labels[i] = grade
    return labels


def grouped(records, x, strategy, tolerance):
    """Sort rows by unique full state identity, keeping X/y/qid exactly aligned."""
    if len(records) != len(x):
        raise ValueError("Row alignment mismatch")
    identities = {}
    groups = defaultdict(list)
    for i, r in enumerate(records):
        identity = (int(r["seed"]), int(r["coverage"]), int(r["slot"]))
        if r["state_id"] in identities and identities[r["state_id"]] != identity:
            raise ValueError("Query mixes missions")
        identities[r["state_id"]] = identity
        groups[r["state_id"]].append(i)
    order = []
    labels = []
    qid = []
    audit = []
    for query, state in enumerate(sorted(groups)):
        ids = sorted(groups[state], key=lambda i: int(records[i]["candidate_id"]))
        values = np.array([float(records[i]["Q_bits"]) for i in ids])
        base = float(records[ids[0]]["Q_EACEG_bits"])
        rel = relevance(values, base, strategy, tolerance)
        if not np.isfinite(values).all():
            raise ValueError("Nonfinite raw values")
        if len({records[i]["candidate_id"] for i in ids}) != len(ids):
            raise ValueError("Duplicate action IDs")
        counts = np.unique(rel, return_counts=True)[1]
        pairs = (len(ids) ** 2 - np.sum(counts**2)) // 2
        informative = len(ids) > 1 and len(counts) > 1
        audit.append(
            dict(
                state_id=state,
                rows=len(ids),
                effective_pairs=int(pairs),
                tied_pairs=int(np.sum(counts * (counts - 1) // 2)),
                identical_labels=len(counts) == 1,
                insufficient_candidates=len(ids) < 2,
                informative=informative,
                grade_counts={str(int(v)): int(np.sum(rel == v)) for v in np.unique(rel)},
            )
        )
        order.extend(ids)
        labels.extend(rel)
        qid.extend([query] * len(ids))
    ix = np.asarray(order, int)
    return (
        np.asarray(x[ix], np.float32),
        np.asarray(labels, np.int32),
        np.asarray(qid, np.int32),
        [records[i] for i in ix],
        audit,
    )


def rank_metrics(records, scores, tolerance):
    groups = defaultdict(list)
    for i, r in enumerate(records):
        groups[r["state_id"]].append(i)
    results = []
    for state, ids in groups.items():
        rr = [records[i] for i in ids]
        q = np.array([float(r["Q_bits"]) for r in rr])
        s = np.asarray(scores)[ids]
        base = float(rr[0]["Q_EACEG_bits"])
        tau = max(tolerance["absolute_bits"], tolerance["relative"] * abs(base))
        # Secondary key is the original EACEG preference, then canonical action ID.
        preference = np.array([float(r["EA_preference_rank"]) for r in rr])
        order = np.lexsort((np.array([int(r["candidate_id"]) for r in rr]), preference, -s))
        selected = int(order[0])
        rel = relevance(q, base, "A", tolerance)

        def ndcg(k):
            if len(np.unique(rel)) < 2:
                return None
            size = min(k, len(q))
            discount = np.log2(np.arange(2, size + 2))
            ideal = np.sort(rel)[::-1][:size]
            denom = np.sum(ideal / discount)
            return float(np.sum(rel[order[:size]] / discount) / denom) if denom > 0 else None

        ea = np.flatnonzero([str(r["is_EACEG"]).lower() in ["true", "1"] for r in rr])
        if len(ea) != 1:
            raise ValueError("Exactly one original EACEG action required in every query")
        results.append(
            dict(
                state_id=state,
                seed=int(rr[0]["seed"]),
                coverage=int(rr[0]["coverage"]),
                candidates=len(q),
                top1_tolerance=float(q[selected] >= q.max() - tau),
                top1_strict=float(q[selected] >= q.max() - max(1e-6, abs(q.max()) * 1e-12)),
                top3_best_recall=float(np.max(q[order[:3]]) >= q.max() - tau),
                NDCG3=ndcg(3),
                NDCG5=ndcg(5),
                regret_bits=float(q.max() - q[selected]),
                advantage_selected_bits=float(q[selected] - base),
                selected_candidate=int(rr[selected]["candidate_id"]),
                EACEG_true_rank=1 + int(np.sum(q > base + tau)),
                EACEG_in_sample=True,
                score_margin=float(s[selected] - s[ea[0]]),
                score_ties_at_max=int(np.sum(abs(s - s.max()) <= 1e-10)),
                scope="within explicitly labeled query action set, not full online set unless exhaustive",
            )
        )
    return results
