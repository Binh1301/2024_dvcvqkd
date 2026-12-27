"""CPU-only planner panel; frozen controllers and physical source stay unchanged.

MCTS here is explicitly the **EACEG-rollout variant**. It must not be combined
under the original random-rollout MCTS label in an existing result panel.
Caches below hold exact values within one decision only; no approximate state
aggregation, cloud resampling, action pruning or cross-observation reuse occurs.
"""
from __future__ import annotations

from collections import OrderedDict
import copy
from dataclasses import replace
from math import ceil, log, sqrt

import numpy as np

from hap_uav_cvqkd.energy.rotary_wing import IEEE2019
from hap_uav_cvqkd.planning.eaceg import select_eaceg

from hap_benchmark.environment import KMAX
from hap_benchmark.policies import NativePolicy
from hap_benchmark.search import SearchPolicy, _best_index, _ProjectedCurrent

METHODS = ("eaceg", "ltr_v1", "beam", "mcts", "cem")
CONFIGS = {
    "eaceg": {"label": "EACEG", "variant": "native_W2_unchanged"},
    "ltr_v1": {"label": "LTR-EACEG V1", "variant": "frozen_V1_unchanged"},
    "beam": {"horizon": 3, "width": 4},
    "mcts": {"horizon": 5, "simulations": 32, "uct_c": sqrt(2),
             "widening_scale": 2, "widening_exponent": .5,
             "rollout_policy": "native_EACEG", "label": "UCT-MCTS (EACEG rollouts)"},
    "cem": {"horizon": 5, "population": 32, "iters": 3, "elite_fraction": .2,
            "smoothing_old_weight": .3},
}


def _exact_key(node):
    """Full causal geometric state; root forecast and config are fixed per call."""
    return (np.ascontiguousarray(node.q, dtype=np.float64).tobytes(),
            float(node.remaining).hex(), float(node.heading).hex(),
            int(node.slot), int(node.clear))


def _remember(cache, key, value, limit):
    cache[key] = value
    cache.move_to_end(key)
    while len(cache) > limit:
        cache.popitem(last=False)
    return value


class _NativeRolloutCurrent(_ProjectedCurrent):
    """Implicit translated view with native one-slot temporal semantics.

    The backing array remains the observed root map. Samples represent its
    translated current state without rasterization; the next forecast is one
    slot after that virtual current, with cumulative displacement measured from
    the backing root array. Native temporal/type/map-identity guards stay active.
    """
    def predict_one_step(self):
        prediction = super().predict_one_step()
        prediction.source_time_s = self.time_s
        prediction.horizon_s = self.config.dt_s
        prediction.time_s = self.time_s + self.config.dt_s
        return prediction


class CpuSearchPolicy(SearchPolicy):
    """SearchPolicy with bounded exact caches; native EACEG MCTS rollouts.

    ``cache=False`` exists for numerical contract tests. Both modes use precisely
    the same number of logical simulations/samples and the same RNG stream.
    Models contain no learned or future-weather state. Cache clearing at every
    ``act`` makes the inherited RNG-only search checkpoint fully resumable.
    """
    def __init__(self, method, cfg, seed, stats, *, cache=True):
        super().__init__(method, copy.deepcopy(cfg), rng_seed=seed,
                         ubar=stats["ubar"], ebar=stats["ebar"])
        self.cache_enabled = bool(cache)

    def act(self, observation, rng=None):
        self._candidate_cache = OrderedDict()
        self._eaceg_cache = OrderedDict()
        self._rollout_cache = OrderedDict()
        self._cpu_counts = dict(candidate_cache_hits=0, eaceg_record_cache_hits=0,
                               rollout_value_cache_hits=0, eaceg_selector_calls=0,
                               eaceg_dense_selector_calls=0, eaceg_candidate_points_final_records=0,
                               eaceg_native_candidate_generator_calls=0,
                               rollout_steps_executed=0, rollout_steps_saved=0)
        # references(cfg) scans native power extrema. Values are reused exactly,
        # not re-estimated, and passed via the native selector's existing API.
        self._native_refs = IEEE2019.references(observation.cfg) if self.method == "mcts" else None
        generator = self.rng if rng is None else rng
        rng_before = copy.deepcopy(generator.bit_generator.state)
        try:
            record = super().act(observation, rng)
            self._cpu_counts["total_contexts_computed"] = self._counts["candidate_calls"] + self._cpu_counts["eaceg_selector_calls"]
            self._cpu_counts["total_final_record_candidate_points"] = self._counts["candidates_generated"] + self._cpu_counts["eaceg_candidate_points_final_records"]
            record["search_metadata"].update(cpu_variant=("eaceg_rollout_mcts" if self.method == "mcts" else "native_search_exact_cache"),
                exact_cache_enabled=self.cache_enabled, exact_cache_scope="one observed current map and one act call",
                **self._cpu_counts)
            return record
        except BaseException:
            # A paused computation has committed no physical action. Rewinding
            # only its local search RNG makes the same decision reproducible on
            # mission resume, instead of silently consuming a second RNG draw.
            generator.bit_generator.state = rng_before
            raise
        finally:
            # Keep no references to a past observation's cached maps or records.
            self._candidate_cache.clear()
            self._eaceg_cache.clear()
            self._rollout_cache.clear()

    __call__ = act

    def _view(self, node):
        view = super()._view(node)
        offset = node.slot - self._root_obs.slot
        if offset:
            view = replace(view, current=_NativeRolloutCurrent(self._root_obs.current, offset))
        return view

    def _record(self, node):
        key = _exact_key(node)
        if self.cache_enabled and key in self._candidate_cache:
            self._cpu_counts["candidate_cache_hits"] += 1
            self._candidate_cache.move_to_end(key)
            return self._candidate_cache[key]
        record = super()._record(node)
        return _remember(self._candidate_cache, key, record, 16) if self.cache_enabled else record

    def _eaceg_record(self, node):
        key = _exact_key(node)
        if self.cache_enabled and key in self._eaceg_cache:
            self._cpu_counts["eaceg_record_cache_hits"] += 1
            self._eaceg_cache.move_to_end(key)
            return self._eaceg_cache[key]
        view = self._view(node)
        record = select_eaceg(view.q, view.remaining_j, view.heading_rad, view.current,
                             references=self._native_refs)
        self._cpu_counts["eaceg_selector_calls"] += 1
        dense = int(record.get("dense_search", False))
        self._cpu_counts["eaceg_dense_selector_calls"] += dense
        self._cpu_counts["eaceg_candidate_points_final_records"] += len(record["q"])
        self._cpu_counts["eaceg_native_candidate_generator_calls"] += 1 + dense
        return _remember(self._eaceg_cache, key, record, 16) if self.cache_enabled else record

    def _rollout_value(self, start):
        key = _exact_key(start)
        if self.cache_enabled and key in self._rollout_cache:
            self._cpu_counts["rollout_value_cache_hits"] += 1
            self._rollout_cache.move_to_end(key)
            value, steps = self._rollout_cache[key]
            self._cpu_counts["rollout_steps_saved"] += steps
            return value, steps
        leaf = start
        steps = 0
        while len(leaf.actions) < self.horizon and not self._terminal(leaf):
            record = self._eaceg_record(leaf)
            action = record["selected"]
            if action is None:
                if record["feasible"].any():
                    raise AssertionError("Native EACEG declined a feasible rollout action")
                break
            leaf = self._child(leaf, record, int(action))
            self._counts["branches_generated"] += 1
            self._cpu_counts["rollout_steps_executed"] += 1
            steps += 1
        result = (self.utility(leaf) / KMAX, steps)
        if self.cache_enabled:
            _remember(self._rollout_cache, key, result, 128)
        return result

    def _mcts(self, root, root_record, rng):
        """The existing UCT tree logic, with deterministic native EACEG rollout."""
        simulations = int(self.config["simulations"])
        c = float(self.config["uct_c"])
        widening = float(self.config["widening_scale"])
        exponent = float(self.config["widening_exponent"])
        tree = [dict(node=root, visits=0, total=0., children=[], record=root_record,
                     order=rng.permutation(np.flatnonzero(root_record["feasible"])), expanded=0)]
        logical_rollout_steps = 0
        for _ in range(simulations):
            path = [0]
            entry = tree[0]
            while len(entry["node"].actions) < self.horizon and not self._terminal(entry["node"]):
                if entry["record"] is None:
                    record = self._record(entry["node"])
                    entry["record"] = record
                    entry["order"] = rng.permutation(np.flatnonzero(record["feasible"]))
                allowed = min(len(entry["order"]), ceil(widening * (entry["visits"] + 1) ** exponent))
                if entry["expanded"] < allowed:
                    action = int(entry["order"][entry["expanded"]])
                    entry["expanded"] += 1
                    child = self._child(entry["node"], entry["record"], action)
                    self._counts["branches_generated"] += 1
                    index = len(tree)
                    entry["children"].append(index)
                    tree.append(dict(node=child, visits=0, total=0., children=[], record=None,
                                     order=None, expanded=0))
                    path.append(index)
                    entry = tree[index]
                    break
                indexes = entry["children"]
                if not indexes:
                    break
                scores = [tree[j]["total"] / tree[j]["visits"]
                          + c * sqrt(log(max(1, entry["visits"])) / tree[j]["visits"])
                          for j in indexes]
                best = _best_index(scores, [tree[j]["node"].actions for j in indexes])
                index = indexes[best]
                path.append(index)
                entry = tree[index]
            value, steps = self._rollout_value(entry["node"])
            logical_rollout_steps += steps
            for index in path:
                tree[index]["visits"] += 1
                tree[index]["total"] += value
        children = tree[0]["children"]
        winner_id = min(children, key=lambda j: (-tree[j]["visits"], tree[j]["node"].actions))
        summary = [dict(action=int(tree[j]["node"].first), visits=tree[j]["visits"],
                        mean_proxy=KMAX * tree[j]["total"] / tree[j]["visits"]) for j in children]
        return tree[winner_id]["node"], dict(simulations=simulations, tree_nodes=len(tree),
            root_actions_visited=len(children), root_children=summary, rollout_steps=logical_rollout_steps,
            selected_root_mean_proxy=KMAX * tree[winner_id]["total"] / tree[winner_id]["visits"],
            horizon=self.horizon, uct_scale=float(KMAX), rollout_policy="native_EACEG",
            label="UCT-MCTS (EACEG rollouts)")


def make(method, seed, stats):
    """Construct the fixed five-method CPU development panel, without NN imports."""
    if method not in METHODS:
        raise ValueError(f"Unknown CPU planner: {method}")
    if method in ("eaceg", "ltr_v1"):
        return NativePolicy(method)
    if method == "beam":
        from .beam_exact import ExactBeamPolicy
        return ExactBeamPolicy(CONFIGS[method], seed, stats["ubar"], stats["ebar"])
    return CpuSearchPolicy(method, CONFIGS[method], seed, stats)
