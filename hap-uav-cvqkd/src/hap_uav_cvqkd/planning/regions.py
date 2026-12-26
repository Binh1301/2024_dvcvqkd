"""Exact native inverse-ray clear-cell rectangle distances."""

import math
import numpy as np
from scipy.spatial import cKDTree
from hap_uav_cvqkd.cloud.information import AdvectedBinarySnapshot


class PredictedClearRegion:
    """Exact distance to the closure of forecast-Clear cell rectangles in UAV metres.

    Rectangle boundaries have the same distance infimum as half-open mask cells.
    Zero distance never substitutes for the original binary sample classifier.
    A KD tree prunes using the largest rectangle half-diagonal, then all remaining
    point-to-rectangle distances are evaluated exactly (no cell-center surrogate).
    """

    def __init__(self, prediction):
        if not isinstance(prediction, AdvectedBinarySnapshot):
            raise ValueError("One-step current-mask prediction required")
        c = prediction.config
        alpha = (c.cloud_screen_altitude_m - c.uav_altitude_m) / (c.hap_altitude_m - c.uav_altitude_m)
        beta = 1 - alpha
        if not 0 < beta <= 1:
            raise ValueError("Cloud layer must be below HAP and at/above UAV")
        center = np.asarray(c.center_xy)
        shift = np.asarray(prediction.displacement_m)
        side = c.side_m
        ny, nx = prediction.mask.shape
        iy, ix = np.nonzero(prediction.mask == 0)
        step = np.array([side / nx, side / ny])
        lower = np.column_stack((ix, iy)) * step
        upper = lower + step
        ref_low = alpha * center - shift
        ref_high = beta * side + alpha * center - shift
        boxes = []
        for tx in range(math.floor(ref_low[0] / side), math.floor(ref_high[0] / side) + 1):
            for ty in range(math.floor(ref_low[1] / side), math.floor(ref_high[1] / side) + 1):
                offset = np.array([tx, ty]) * side + shift - alpha * center
                lo = np.maximum((lower + offset) / beta, 0)
                hi = np.minimum((upper + offset) / beta, side)
                valid = np.all(hi > lo, axis=1)
                if valid.any():
                    boxes.append((lo[valid], hi[valid]))
        self.empty = not boxes
        if self.empty:
            self.lower = self.upper = np.empty((0, 2))
            self.tree = None
            return
        self.lower = np.concatenate([b[0] for b in boxes])
        self.upper = np.concatenate([b[1] for b in boxes])
        centers = (self.lower + self.upper) / 2
        self.tree = cKDTree(centers)
        self.radius = float(np.linalg.norm((self.upper - self.lower) / 2, axis=1).max())

    def distances(self, points):
        p = np.asarray(points, float)
        if p.ndim != 2 or p.shape[1] != 2 or not np.isfinite(p).all():
            raise ValueError("Finite Nx2 points required")
        if not len(p):
            return np.empty(0)
        if self.empty:
            return np.full(len(p), np.inf)
        _, nearest = self.tree.query(p, k=1)
        delta = np.maximum(np.maximum(self.lower[nearest] - p, p - self.upper[nearest]), 0.0)
        upper_bound = np.linalg.norm(delta, axis=1)
        neighbors = self.tree.query_ball_point(p, upper_bound + self.radius + 1e-9, return_sorted=False)
        lengths = np.fromiter((len(v) for v in neighbors), dtype=np.int64, count=len(p))
        assert np.all(lengths > 0)
        rect = np.concatenate(neighbors).astype(np.int64, copy=False)
        point = np.repeat(np.arange(len(p)), lengths)
        delta = np.maximum(np.maximum(self.lower[rect] - p[point], p[point] - self.upper[rect]), 0.0)
        squared = np.einsum("ij,ij->i", delta, delta)
        return np.sqrt(np.minimum.reduceat(squared, np.r_[0, np.cumsum(lengths)[:-1]]))


def escape_choice(record, distance):
    ids = np.flatnonzero(record["feasible"])
    if not len(ids):
        return None
    ids = ids[np.abs(distance[ids] - distance[ids].min()) <= 1e-10]
    ids = ids[np.abs(record["E"][ids] - record["E"][ids].min()) <= 1e-10]
    ids = ids[np.abs(record["D"][ids] - record["D"][ids].min()) <= 1e-10]
    return int(ids.min())


def blocked_episodes(actual, dt_s=1.0):
    """Observed completed-slot runs; do not assign a recovery to terminal censoring."""
    a = np.asarray(actual)
    if a.ndim != 1 or len(a) < 1 or not np.isin(a, [0, 1]).all() or not np.isfinite(dt_s) or dt_s <= 0:
        raise ValueError("Binary endpoint sequence and positive dt required")
    episodes = []
    k = 1
    while k < len(a):
        if a[k] == 0:
            k += 1
            continue
        start = k
        while k < len(a) and a[k] == 1:
            k += 1
        ended = k < len(a)
        episodes.append(
            dict(
                start_slot=start,
                end_slot=k - 1,
                observed_blocked_duration_s=(k - start) * dt_s,
                recovered=ended,
                recovery_time_s=(k - start) * dt_s if ended else None,
                right_censored=not ended,
                left_truncated=bool(start == 1 and a[0] == 1),
            )
        )
    return episodes
