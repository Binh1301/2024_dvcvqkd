"""Hash-bound native XGBRanker loading, including its early-stopping range."""

from functools import lru_cache
from xgboost import XGBRanker
from hap_uav_cvqkd.resources import RESOURCE_ROOT, read, sha, verify_resources


def frozen_selection() -> dict:
    """Return the recorded V1 deployment settings without retuning."""
    verify_resources()
    return read(RESOURCE_ROOT / "models/final_frozen.json")


@lru_cache(maxsize=1)
def load_frozen():
    """Load 41 stored rounds; native wrapper predicts through best iteration 25."""
    selection = frozen_selection()
    folder = RESOURCE_ROOT / "models" / selection["selected_hybrid"]["model"]
    receipt = read(folder / "receipt.json")
    if (
        sha(folder / "model.ubj") != selection["model_sha256"]
        or receipt["model_sha256"] != selection["model_sha256"]
    ):
        raise ValueError("Frozen checkpoint/receipt identity mismatch")
    model = XGBRanker()
    model.load_model(folder / "model.ubj")
    if (
        model.n_features_in_ != 32
        or model.best_iteration != 25
        or model.get_booster().num_boosted_rounds() != 41
    ):
        raise ValueError("Unexpected frozen V1 schema or prediction range")
    return model
