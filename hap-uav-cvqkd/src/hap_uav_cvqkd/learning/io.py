"""Native split-contract compatibility, backed only by packaged metadata."""

from hap_uav_cvqkd.resources import RESOURCE_ROOT, config, read

OUT = RESOURCE_ROOT
CFG = config()
SPLITS = read(RESOURCE_ROOT / "splits.json")
TRAIN = set(SPLITS["train_seeds"])
CALIBRATION = set(SPLITS["calibration_seeds"])
ASSESSMENT = set(SPLITS["development_assessment_seeds"])
EXCLUDED = set(SPLITS["excluded_original_internal_test_seeds"])


def role(seed):
    if seed in TRAIN:
        return "train"
    if seed in CALIBRATION:
        return "calibration"
    if seed in ASSESSMENT:
        return "development_assessment"
    raise ValueError("Excluded original internal-test or unknown seed")


def allow(seed):
    assigned = role(int(seed))
    if assigned == "development_assessment" and not (OUT / "models/final_frozen.json").exists():
        raise RuntimeError("Development assessment opens only after configuration freeze")
    return assigned
