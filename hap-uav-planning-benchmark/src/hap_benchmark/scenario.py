"""Offline native weather construction, isolated from all policy observations.

The stateless calibration below reproduces the native ``projected_weights``
and ``calibrate`` routines (audit_experiment.py lines117--170, source SHA256
35509d51a7753525c40484808d233a1656f682e616fed6f20dc03ef690d4ef0f).
The original repository is not imported or needed at runtime.
"""
from __future__ import annotations

from dataclasses import asdict, replace
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile

import numpy as np

from hap_uav_cvqkd.cloud.generator import CloudConfig, CloudSimulator
from hap_uav_cvqkd.resources import RESOURCE_ROOT, config, read

TARGETS = (0.2, 0.4, 0.6, 0.8)
COVERAGES = (20, 40, 60, 80)
NATIVE_CALIBRATION_SOURCE_SHA256 = "35509d51a7753525c40484808d233a1656f682e616fed6f20dc03ef690d4ef0f"


def digest(path: Path) -> str:
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def projected_weights(cfg=None):
    """Exact inverse-ray cell area on the UAV operating square, native arithmetic."""
    c = config() if cfg is None else cfg
    fraction = (c.cloud_screen_altitude_m - c.uav_altitude_m) / (c.hap_altitude_m - c.uav_altitude_m)
    edge = (np.arange(51) * 40.0 - fraction * c.center_xy[0]) / (1 - fraction)
    if c.center_xy[0] != c.center_xy[1] or c.center_xy[0] != 1000:
        raise ValueError("Calibration requires the frozen centered native geometry")
    lengths = np.diff(np.clip(edge, 0.0, c.side_m))
    weights = np.outer(lengths, lengths) / c.side_m ** 2
    if abs(math.fsum(weights.ravel()) - 1) >= 1e-14:
        raise ValueError("Projected area weights do not integrate to one")
    return weights


def calibrate(raw, weights=None):
    """Native nearest attainable projected time-area quantiles over frames1..3000.

    Raw Gaussian values stay float64. One stable sort is shared by all four
    conditions. Ties favor the larger clear mass, exactly as the native routine.
    """
    raw = np.asarray(raw)
    weights = projected_weights() if weights is None else np.asarray(weights)
    if raw.shape != (3001, 50, 50) or raw.dtype != np.float64:
        raise ValueError("Native calibration needs all3001 float64 Gaussian frames")
    if not np.isfinite(raw).all() or weights.shape != (50, 50):
        raise ValueError("Invalid native calibration inputs")
    denominator = 324000000
    units = np.rint(weights * denominator).astype(np.int64)
    if units.sum() != denominator:
        raise ValueError("Frozen geometry area denominator changed")
    np.testing.assert_allclose(units / denominator, weights, rtol=0, atol=2e-16)
    positive = units > 0
    values = raw[1:, positive].ravel()
    unit_values = np.tile(units[positive], len(raw) - 1)
    order = np.argsort(values, kind="stable")
    values = values[order]
    unit_values = unit_values[order]
    cumulative = np.cumsum(unit_values, dtype=np.int64)
    ends = np.r_[np.flatnonzero(values[1:] != values[:-1]), len(values) - 1]
    positions = np.r_[0, ends + 1]
    masses = np.r_[0, cumulative[ends]]
    total = int(denominator * (len(raw) - 1))
    if masses[-1] != total:
        raise ValueError("Calibration mass mismatch")
    result = {}
    for fraction in TARGETS:
        desired = (1 - fraction) * total
        j = int(np.searchsorted(masses, desired))
        choices = sorted(set([min(j, len(masses) - 1), max(0, j - 1)]))
        chosen = min(choices, key=lambda i: (abs(total - int(masses[i]) - fraction * total), -int(masses[i])))
        rank = int(positions[chosen])
        gamma = (float(np.nextafter(values[0], -np.inf)) if rank == 0 else
                 float(values[-1]) if rank == len(values) else float(values[rank - 1] / 2 + values[rank] / 2))
        achieved = (total - int(masses[chosen])) / total
        result[int(round(fraction * 100))] = dict(
            threshold=gamma, achieved_projected_fraction=achieved,
            absolute_target_error=abs(achieved - fraction),
        )
    return result


def historical_exclusions():
    """Only already exposed metadata plus protected SHA256 denylist, no outcomes."""
    split = read(RESOURCE_ROOT / "splits.json")
    seeds = {int(seed) for values in split.values() for seed in values}
    comparison = read(RESOURCE_ROOT / "comparison.json")
    seeds.update(map(int, comparison["development_seeds"]))
    seeds.add(int(comparison["representative_seed"]))
    hashes = set(read(RESOURCE_ROOT / "reserved_seed_hashes.json")["hashes"])
    return seeds, hashes


def validate_seed(seed):
    if type(seed) is not int or not 0 <= seed < 2**128:
        raise ValueError("Weather root must be a nonnegative integer below2**128")
    seeds, hashes = historical_exclusions()
    if seed in seeds or hashlib.sha256(str(seed).encode()).hexdigest() in hashes:
        raise ValueError("Refusing historical, internal-test or protected weather root")


def native_cloud_config(root_seed):
    """Exact old24km Gaussian recurrence; only independent root is replaced."""
    return replace(CloudConfig(**read(RESOURCE_ROOT / "representative_weather.json")["config"]), seed=root_seed)


def generate_raw(root_seed, *, representative_regression=False):
    """Return the precise50-column crop without exposing hidden Gaussian halo to policy."""
    if not representative_regression:
        validate_seed(root_seed)
    elif root_seed != 529959808:
        raise ValueError("Only the packaged exposed representative is allowed for regression")
    simulator = CloudSimulator(native_cloud_config(root_seed))
    raw = np.empty((3001, 50, 50), dtype=np.float64)
    for slot in range(3001):
        frame = simulator.frame() if slot == 0 else simulator.step()
        raw[slot] = frame.raw_noise[:, 50:100]
    return raw


def verify_representative_calibration():
    """Recompute thresholds and all labels without reading original-repo artifacts."""
    from hap_uav_cvqkd.cloud.weather import representative

    raw = generate_raw(529959808, representative_regression=True)
    calibrated = calibrate(raw)
    archived = read(RESOURCE_ROOT / "representative_weather.json")
    rows = []
    for coverage in COVERAGES:
        threshold = calibrated[coverage]["threshold"]
        expected = archived["thresholds"][str(coverage)]
        if threshold != expected:
            raise ValueError(f"Native threshold discrepancy p{coverage}: {threshold!r} != {expected!r}")
        np.testing.assert_array_equal((raw > threshold).astype(np.uint8), representative(coverage))
        rows.append(dict(coverage_pct=coverage, threshold=threshold, all_frames_equal=True))
    return dict(status="CURRENTLY_VERIFIED_PASS", frames=3001, conditions=rows,
                calibration_source_sha256=NATIVE_CALIBRATION_SOURCE_SHA256)


def load_tape(path):
    tape = np.load(Path(path), mmap_mode="r", allow_pickle=False)
    if tape.shape != (3001, 50, 50) or tape.dtype != np.uint8:
        raise ValueError("Invalid native mission tape")
    return tape


def _write_json_atomic(path, value):
    path = Path(path)
    temporary = path.with_name(path.name + ".partial")
    temporary.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def build(root_seed: int, output: Path) -> dict:
    """Atomically seal a new root's four same-noise scenarios; resume verifies hashes.

    The caller's stage guard must authorize the root's role before this method
    is called. This builder contains no evaluation roster or outcome-driven
    root selection. Existing sealed artifacts cannot be overwritten.
    """
    validate_seed(root_seed)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    metadata_path = output / "scenario.json"
    if metadata_path.exists():
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        if metadata["root_seed"] != root_seed or metadata["cloud_config"] != asdict(native_cloud_config(root_seed)):
            raise ValueError("Scenario resume root/config mismatch")
        for rel, expected in metadata["files"].items():
            if digest(output / rel) != expected:
                raise ValueError("Scenario resume file identity mismatch: " + rel)
        return metadata
    raw = generate_raw(root_seed)
    raw_sha = hashlib.sha256(memoryview(raw)).hexdigest()
    calibrated = calibrate(raw)
    weights = projected_weights()
    metadata = dict(
        schema="native-horizon-mean-projected-weather-v1", root_seed=root_seed,
        cloud_config=asdict(native_cloud_config(root_seed)), calibration_frames="arrival1..3000",
        raw_dtype=str(raw.dtype), raw_crop_sha256=raw_sha, raw_crop_x=[50, 100],
        calibration_source_sha256=NATIVE_CALIBRATION_SOURCE_SHA256,
        builder_sha256=digest(Path(__file__)), files={}, tapes={}, conditions={},
        policy_receives="detached current binary mask only; no root, target, threshold or future",
    )
    for coverage in COVERAGES:
        item = dict(calibrated[coverage])
        masks = (raw > item["threshold"]).astype(np.uint8)
        item["target_coverage_pct"] = coverage
        item["measured_cloud_layer_coverage_pct"] = float(np.mean(masks[1:]) * 100)
        # The integer-unit result above is the exact calibration statistic.
        item["measured_projected_coverage_pct"] = float(item["achieved_projected_fraction"] * 100)
        item["frame0_projected_coverage_pct"] = float(np.sum(masks[0] * weights) * 100)
        name = f"p{coverage}.npy"
        temporary = output / (name + ".partial")
        with temporary.open("wb") as stream:
            np.save(stream, masks, allow_pickle=False)
        os.replace(temporary, output / name)
        metadata["files"][name] = digest(output / name)
        metadata["tapes"][str(coverage)] = name
        metadata["conditions"][str(coverage)] = item
    metadata["scenario_id"] = hashlib.sha256(json.dumps(metadata, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    _write_json_atomic(metadata_path, metadata)
    # Raw Gaussian fields are reproducible from the sealed config; only their
    # hash and exact thresholds are kept, avoiding a60MB duplicate per root.
    return metadata
