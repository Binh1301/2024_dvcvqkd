"""Original proposed EACEG, pinned to the author-confirmed W2 configuration.

This is an entrypoint, not a replacement cloud/trajectory implementation.
The historical reference in hap_uav_cvqkd.planning.eaceg_reference and the CE-EG baseline remain byte-for-byte
unchanged. Both use the SAME BinaryCloudSnapshot.predict_one_step,
PredictedClearRegion.distances, candidate generator and hard Clear-first filter.

Minimize S = .60*d_clear/D_ref + .25*E/E_ref + .15*r_center/D_ref.
No multi-step prediction, continuous-G observation, key-aware utility, dynamic
energy price or boundary-candidate augmentation is introduced here.
"""

from hap_uav_cvqkd.planning import eaceg_reference as _reference
from hap_uav_cvqkd.planning.baselines import DEFAULT_CONFIG, IEEE2019, candidates
from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot, AdvectedBinarySnapshot, select_cloud_aware
from hap_uav_cvqkd.planning.regions import PredictedClearRegion

ALGORITHM_NAME = "EACEG"
ORIGINAL_WEIGHTS = _reference.Weights(0.60, 0.25, 0.15)


def select_eaceg(q, remaining, heading, current, references=None):
    """Call the unchanged original selector, with fixed W2 and no future input."""
    return _reference.select_eaceg(q, remaining, heading, current, ORIGINAL_WEIGHTS, references)


def run_eaceg(masks, cfg=DEFAULT_CONFIG, horizon=3000):
    """Rerun the original implementation; Actual is evaluated after path freeze."""
    return _reference.run_eaceg(masks, cfg, ORIGINAL_WEIGHTS, horizon)


__all__ = [
    "ALGORITHM_NAME",
    "ORIGINAL_WEIGHTS",
    "select_eaceg",
    "run_eaceg",
    "BinaryCloudSnapshot",
    "AdvectedBinarySnapshot",
    "PredictedClearRegion",
    "candidates",
    "IEEE2019",
    "select_cloud_aware",
]
