"""Recorded B_pair_H1 training recipe; never overwrites the frozen checkpoint."""

from __future__ import annotations
from pathlib import Path
import hashlib
import numpy as np
from xgboost import XGBRanker
from hap_uav_cvqkd.resources import RESOURCE_ROOT, read, sha, verify_resources
from hap_uav_cvqkd.io import save
from .dataset import load_role
from .labels import grouped, tolerance_from_training
from .io import EXCLUDED


def informative(x, y, qid, audit):
    keep = np.isin(qid, [i for i, row in enumerate(audit) if row["informative"]])
    if not keep.any():
        raise ValueError("No informative ranking queries")
    return x[keep], y[keep], qid[keep]


def train(output: Path, data_dir=None) -> dict:
    """Fit the unchanged finite recipe on seed-separated training/calibration data."""
    verify_resources()
    output = output.resolve()
    if output.is_relative_to(RESOURCE_ROOT.resolve()):
        raise ValueError("Training output must not modify frozen resources")
    path = output / "model.ubj"
    if path.exists():
        raise FileExistsError(path)
    tr, xt = load_role("train", data_dir)
    va, xv = load_role("calibration", data_dir)
    tr_seeds, va_seeds = [{int(r["seed"]) for r in rows} for rows in [tr, va]]
    if tr_seeds & va_seeds or (tr_seeds | va_seeds) & EXCLUDED:
        raise ValueError("Training/calibration seed separation or reserved-seed violation")
    denied = set(read(RESOURCE_ROOT / "reserved_seed_hashes.json")["hashes"])
    if any(hashlib.sha256(str(s).encode()).hexdigest() in denied for s in tr_seeds | va_seeds):
        raise ValueError("Reserved publication/internal-test seed is forbidden")
    tolerance = tolerance_from_training(tr)
    xt, yt, qt, tr, at = grouped(tr, xt, "B", tolerance)
    xv, yv, qv, va, av = grouped(va, xv, "B", tolerance)
    native = read(RESOURCE_ROOT / "models/B_pair_H1/receipt.json")
    spec = native["spec"]
    parameters = dict(spec["parameters"])
    parameters["eval_metric"] = ["ndcg@3", "ndcg@5"]
    parameters["early_stopping_rounds"] = spec["early_stopping_rounds"]
    model = XGBRanker(**parameters)
    a, b, c = informative(xt, yt, qt, at)
    d, e, f = informative(xv, yv, qv, av)
    model.fit(a, b, qid=c, eval_set=[(d, e)], eval_qid=[f], verbose=False)
    output.mkdir(parents=True, exist_ok=True)
    model.save_model(path)
    restored = XGBRanker()
    restored.load_model(path)
    np.testing.assert_array_equal(model.predict(xv), restored.predict(xv))
    receipt = dict(
        status="CURRENTLY_VERIFIED_PASS",
        train_rows=len(tr),
        calibration_rows=len(va),
        train_seeds=sorted(tr_seeds),
        calibration_seeds=sorted(va_seeds),
        tolerance=tolerance,
        model_sha256=sha(path),
        stored_rounds=model.get_booster().num_boosted_rounds(),
        best_iteration=model.best_iteration,
        frozen_checkpoint_overwritten=False,
        seed_separation_verified=True,
        original_V1_training_recipe=True,
        scope="Bounded train/calibration recipe reproduction; no publication evaluation",
    )
    if data_dir is None:
        from .ranker import load_frozen

        np.testing.assert_array_equal(model.predict(xv), load_frozen().predict(xv))
        receipt["calibration_scores_identical_to_frozen_V1"] = True
        receipt["checkpoint_bytes_identical_to_frozen_V1"] = sha(path) == native["model_sha256"]
    save(output / "receipt.json", receipt)
    return receipt
