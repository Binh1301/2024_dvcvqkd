"""Native synthetic weather and explicitly exposed representative fixtures."""

from __future__ import annotations
from dataclasses import replace
import hashlib
import numpy as np
from hap_uav_cvqkd.resources import RESOURCE_ROOT, read
from .generator import CloudConfig, CloudSimulator


def representative(coverage: int, seed: int = 529959808) -> np.ndarray:
    """Read the included complete development masks; no fallback seed lookup."""
    if seed != 529959808 or coverage not in [20, 40, 60, 80]:
        raise ValueError("Only exposed representative seed 529959808 and coverage20/40/60/80 are included")
    with np.load(RESOURCE_ROOT / "representative_clouds.npz", allow_pickle=False) as archive:
        return archive[f"p{coverage}"]


def synthetic(seed: int, coverage: int, horizon: int) -> np.ndarray:
    """Generate a labeled demo with original recurrence and frame-zero threshold."""
    excluded = read(RESOURCE_ROOT / "splits.json")["excluded_original_internal_test_seeds"]
    reserved = read(RESOURCE_ROOT / "reserved_seed_hashes.json")["hashes"]
    if (
        seed in excluded
        or hashlib.sha256(str(seed).encode()).hexdigest() in reserved
        or seed < 0
        or coverage not in [20, 40, 60, 80]
        or not 1 <= horizon <= 3000
    ):
        raise ValueError("Nonreserved nonnegative demo seed, supported coverage and horizon1..3000 required")
    parameters = read(RESOURCE_ROOT / "cloud.json")
    cfg = replace(
        CloudConfig(**parameters), seed=seed, duration_s=float(horizon), target_coverage=coverage / 100
    )
    simulator = CloudSimulator(cfg)
    masks = np.empty((horizon + 1, cfg.ny, cfg.nx), np.uint8)
    for slot in range(horizon + 1):
        masks[slot] = (simulator.frame() if slot == 0 else simulator.step()).mask
    return masks


def regenerate_representative() -> dict:
    """Reproduce all saved masks from the original 24km generator and thresholds."""
    receipt = read(RESOURCE_ROOT / "representative_weather.json")
    simulator = CloudSimulator(CloudConfig(**receipt["config"]))
    expected = {p: representative(p) for p in [20, 40, 60, 80]}
    for slot in range(3001):
        raw = (simulator.frame() if slot == 0 else simulator.step()).raw_noise[:, 50:100]
        for p, masks in expected.items():
            np.testing.assert_array_equal(raw > receipt["thresholds"][str(p)], masks[slot])
    return dict(
        status="CURRENTLY_VERIFIED_PASS",
        frames=3001,
        conditions=4,
        seed=receipt["seed"],
        scope="Exact native raw recurrence and archived thresholds; exposed development fixture",
    )
