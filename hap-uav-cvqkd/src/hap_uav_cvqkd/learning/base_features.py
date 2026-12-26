"""Causal, inexpensive features from one current binary observation only."""

from dataclasses import dataclass
import numpy as np
from scipy.ndimage import uniform_filter
from hap_uav_cvqkd.cloud.geometry import cloud_intersection

FEATURES = (
    "current_x_fraction",
    "current_y_fraction",
    "candidate_x_fraction",
    "candidate_y_fraction",
    "move_x_fraction",
    "move_y_fraction",
    "center_distance_fraction",
    "movement_distance_fraction",
    "movement_energy_fraction",
    "remaining_energy_fraction",
    "remaining_after_action_fraction",
    "predicted_blockage",
    "distance_to_clear_fraction",
    "no_clear_region",
    "local_predicted_blockage_fraction",
    "current_mask_layer_coverage",
    "mission_progress",
    "past_clear_time_fraction",
    "past_clear_fraction",
    "current_blockage",
)
DISTANCE_FEATURE = FEATURES.index("distance_to_clear_fraction")


@dataclass(frozen=True)
class Observation:
    q: np.ndarray
    remaining_j: float
    heading_rad: float
    slot: int
    past_clear_slots: int

    def validate(self, cfg, horizon):
        q = np.asarray(self.q)
        if (
            q.shape != (2,)
            or not np.isfinite(q).all()
            or np.any(q < 0)
            or np.any(q > cfg.side_m)
            or not np.isfinite(self.remaining_j)
            or not 0 <= self.remaining_j <= cfg.energy_j
            or not np.isfinite(self.heading_rad)
            or type(self.slot) is not int
            or not 0 <= self.slot < horizon
            or type(self.past_clear_slots) is not int
            or not 0 <= self.past_clear_slots <= self.slot
        ):
            raise ValueError("Invalid causal state")


def extract(
    observation, current, prediction, record, ids, clear_distance, no_clear_region, references, horizon=3000
):
    """One matrix over eligible actions; no seed, teacher cost or future map input.

    Local coverage is a feature-only mean on the CURRENT periodic binary grid,
    sampled at inverse-advected ray coordinates. It never changes a mask label.
    The simulator does not record measured quantum transmittances, so observed
    cluster counts are deliberately not fabricated. Past Clear time is causal;
    fs*Clear-time would be an exactly redundant expected-signal-count feature.
    """
    cfg = current.config
    observation.validate(cfg, horizon)
    ids = np.asarray(ids, dtype=int)
    if ids.ndim != 1 or not len(ids) or not record["eligible"][ids].all():
        raise ValueError("Nonempty eligible candidate indices required")
    if prediction.mask is not current.mask:
        raise ValueError("Features require the original current-mask predictor")
    q = record["q"][ids]
    delta = q - observation.q
    reach = cfg.vmax_m_s * cfg.dt_s
    ray = cloud_intersection(q, cfg)
    reference = (ray - np.asarray(prediction.displacement_m)) % cfg.side_m
    ny, nx = current.mask.shape
    ix = np.floor(reference[:, 0] / (cfg.side_m / nx)).astype(int)
    iy = np.floor(reference[:, 1] / (cfg.side_m / ny)).astype(int)
    local_map = uniform_filter(np.asarray(current.mask, float), size=5, mode="wrap")
    local = np.clip(local_map[iy, ix], 0.0, 1.0)
    current_blockage = int(current.sample_blockage(np.asarray(observation.q)[None])[0])
    if current_blockage not in (0, 1):
        raise ValueError("Undefined current blockage is not Clear")
    n = len(ids)
    constant = lambda value: np.full(n, value, float)
    x = np.column_stack(
        (
            constant(observation.q[0] / cfg.side_m),
            constant(observation.q[1] / cfg.side_m),
            q[:, 0] / cfg.side_m,
            q[:, 1] / cfg.side_m,
            delta[:, 0] / reach,
            delta[:, 1] / reach,
            record["D"][ids] / references[0],
            record["d"][ids] / reach,
            record["E"][ids] / references[1],
            constant(observation.remaining_j / cfg.energy_j),
            (observation.remaining_j - record["E"][ids]) / cfg.energy_j,
            record["candidate_predicted_blockage"][ids],
            clear_distance[ids] / references[0],
            constant(float(no_clear_region)),
            local,
            constant(float(np.mean(current.mask))),
            constant(observation.slot / horizon),
            constant(observation.past_clear_slots / horizon),
            constant(observation.past_clear_slots / max(observation.slot, 1)),
            constant(current_blockage),
        )
    ).astype(np.float32)
    finite = np.isfinite(x)
    if no_clear_region:
        finite[:, DISTANCE_FEATURE] = np.isnan(x[:, DISTANCE_FEATURE])
    if x.shape != (n, len(FEATURES)) or not finite.all():
        raise ValueError("Unexpected nonfinite features; only undefined Clear-distance may be missing")
    return x
