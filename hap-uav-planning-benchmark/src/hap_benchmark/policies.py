"""Deployment adapters; policy inputs contain only permitted observations."""
from __future__ import annotations
import copy
from pathlib import Path
import numpy as np

from hap_uav_cvqkd.learning.base_features import Observation
from hap_uav_cvqkd.learning.ranker import load_frozen, frozen_selection
from hap_uav_cvqkd.planning.eaceg import select_eaceg
from hap_uav_cvqkd.planning.ltr_eaceg import select


class NativePolicy:
    def __init__(self, method):
        if method not in ("ltr_v1", "eaceg"):
            raise ValueError(method)
        self.method = method
        self.model = load_frozen() if method == "ltr_v1" else None
        self.spec = frozen_selection()["selected_hybrid"] if self.model is not None else None

    def act(self, obs, rng=None):
        if self.method == "eaceg":
            return select_eaceg(obs.q, obs.remaining_j, obs.heading_rad, obs.current)
        native = Observation(obs.q, obs.remaining_j, obs.heading_rad, obs.slot, obs.past_clear_slots)
        return select(native, obs.current, self.model, **{k: self.spec[k] for k in ("kind", "policy", "horizon", "schema", "threshold")})

    def state_dict(self):
        return {"method": self.method}

    def load_state_dict(self, state):
        if state != self.state_dict():
            raise ValueError("Native deployment identity differs")


class NeuralPolicy:
    def __init__(self, checkpoint, seed=0):
        from .training import load_for_inference
        self.learner = load_for_inference(Path(checkpoint))
        self.rng = np.random.default_rng(seed)

    def act(self, obs, rng=None):
        from .environment import candidate_batch
        from .neural import sample_from_batch
        batch = candidate_batch(obs)
        if not batch.record["feasible"].any():
            return dict(batch.record, selected=None)
        action, _, _ = self.learner.act(sample_from_batch(batch), self.rng if rng is None else rng, explore=False)
        return dict(batch.record, selected=int(action))

    def state_dict(self):
        return {"rng": copy.deepcopy(self.rng.bit_generator.state)}

    def load_state_dict(self, state):
        self.rng.bit_generator.state = state["rng"]


def make_policy(method, config, *, model=None, rng_seed=0, train_statistics=None):
    if method in ("ltr_v1", "eaceg"):
        return NativePolicy(method)
    if method == "ranknet":
        from .ranknet import RankNetPolicy
        threshold = config["threshold"]
        return RankNetPolicy(model, float("inf") if threshold == "inf" else threshold)
    if method in ("beam", "mcts", "cem"):
        from .search import SearchPolicy
        if train_statistics is None:
            raise ValueError("Search utility requires train-only EACEG statistics")
        return SearchPolicy(method, config, rng_seed=rng_seed, ubar=train_statistics["ubar"], ebar=train_statistics["ebar"])
    if method in ("a2c", "dqn", "ppo", "d3qn", "sac"):
        if model is None:
            raise ValueError("Trained checkpoint required")
        return NeuralPolicy(model, rng_seed)
    raise ValueError(f"No verified implementation for {method}")
