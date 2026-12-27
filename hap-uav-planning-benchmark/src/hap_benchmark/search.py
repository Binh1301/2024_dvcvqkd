"""Fixed-work causal planners on the complete native physical action set.

These are benchmark adaptations, not reproductions of another paper's full
system. All three use the same train-calibrated clear-slot/tail proxy. Neither
an environment nor a future cloud tape is accepted by this module.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from itertools import product
from math import ceil, floor, log, sqrt
import copy

import numpy as np

from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot, AdvectedBinarySnapshot
from hap_uav_cvqkd.energy.rotary_wing import IEEE2019
from hap_uav_cvqkd.planning.baselines import (
    candidate_offsets,
    extra_candidate_offsets,
    candidates as native_candidates,
)

from .environment import KMAX, PolicyObservation, candidate_record

TIE_ATOL = 1e-10


def config_grid(method: str) -> list[dict]:
    """The prespecified grids, with the four equivalent H=1 beams removed."""
    if method == "beam":
        return [dict(horizon=h, width=b) for h, b in product((1, 3, 5, 10), (2, 4, 8, 16))
                if h != 1 or b == 2]
    if method == "mcts":
        return [dict(horizon=h, simulations=n) for h, n in product((3, 5, 10), (16, 32, 64, 128, 256))]
    if method == "cem":
        return [dict(horizon=h, population=p, iters=i)
                for h, p, i in product((3, 5, 10), (32, 64), (2, 4))]
    raise ValueError(f"Unknown search method: {method}")


def forecast(current: BinaryCloudSnapshot, steps: int) -> AdvectedBinarySnapshot:
    """Native rigid inverse advection with cumulative, unrounded displacement.

    A multi-step forecast does not resample pixels at intermediate steps. The
    actual native AdvectedBinarySnapshot class evaluates the translated map.
    The h=1 result is exactly the source predictor, including its attributes.
    """
    if not isinstance(steps, int) or steps < 1:
        raise ValueError("A positive integer forecast horizon is required")
    root = current.root if isinstance(current, _ProjectedCurrent) else current
    offset = current.offset if isinstance(current, _ProjectedCurrent) else 0
    result = root.predict_one_step()
    total = offset + steps
    result.horizon_s = total * root.config.dt_s
    result.time_s = root.time_s + result.horizon_s
    result.displacement_m = (root.config.wind_x_m_s * result.horizon_s, 0.0)
    result.displacement_cells = (
        result.displacement_m[0] / (root.config.side_m / root.mask.shape[1]), 0.0
    )
    return result


class _ProjectedCurrent(BinaryCloudSnapshot):
    """A causal projected view retaining the original map, without rasterization."""
    def __init__(self, root: BinaryCloudSnapshot, offset: int):
        self.root = root
        self.offset = offset
        super().__init__(root.mask, root.attenuation,
                         root.time_s + offset * root.config.dt_s, root.config)

    def sample_blockage(self, q):
        return forecast(self.root, self.offset).sample_blockage(q)

    def predict_one_step(self):
        return forecast(self.root, self.offset + 1)


@dataclass(slots=True)
class _Node:
    q: np.ndarray
    remaining: float
    heading: float
    slot: int
    clear: int = 0
    actions: tuple[int, ...] = ()

    @property
    def first(self):
        return self.actions[0] if self.actions else None


def _best_index(values, paths) -> int:
    values = np.asarray(values, dtype=float)
    tied = np.flatnonzero(values >= values.max() - TIE_ATOL)
    return min(map(int, tied), key=lambda i: paths[i])


def _top_indices(values, paths, count: int) -> list[int]:
    """Descending utility; canonical action-sequence order within numeric ties."""
    remaining = list(range(len(values)))
    selected = []
    for _ in range(min(count, len(remaining))):
        j = _best_index([values[i] for i in remaining], [paths[i] for i in remaining])
        selected.append(remaining.pop(j))
    return selected


def _slot_energy_lower_bound(cfg) -> float:
    """Conservative analytic envelope; not an optimized/minimum-power estimate.

    Profile and drag terms increase with nonnegative speed; the induced term
    decreases. On every speed interval take the increasing terms at its left
    end and the decreasing term at its right end. Their sum bounds the native
    power below throughout that interval. The extra speed/roundoff margins are
    conservative relative to the native speed-feasibility tolerance. A value
    below this envelope certifies that *no* native candidate can be affordable.
    All unresolved cases still use the native candidate arrays themselves.
    """
    edges = np.linspace(0.0, cfg.vmax_m_s + 1e-8 / cfg.dt_s, 4097)
    lo, hi = edges[:-1], edges[1:]
    model = IEEE2019
    xhi = hi * hi / (2 * model.v0 * model.v0)
    lower = (model.P0 * (1 + 3 * lo * lo / model.U_tip_m_s ** 2)
             + model.Pi / np.sqrt(np.sqrt(1 + xhi * xhi) + xhi)
             + 0.5 * model.d0 * model.rho_kg_m3 * model.s * model.A_m2 * lo ** 3)
    return float(max(0.0, lower.min() - 1e-8) * cfg.dt_s)


class MovementTokens:
    """Stable physical tokens, independent of a node's filtered legal indexes.

    Token 0 is hover; the following tokens are the native fixed Cartesian
    ring offsets; one token means toward-centre up to maximum reach; remaining
    tokens are the fixed dense-only Cartesian offsets. Coarse order is retained
    by the frozen generator when dense actions are appended. This exact mapping
    is tested against the native positions. Dense-only tokens are unavailable
    at coarse nodes. No nearest-neighbour projection or extra action is used.
    """
    def __init__(self, cfg):
        coarse = candidate_offsets(cfg.vmax_m_s, cfg.dt_s, cfg.directions, IEEE2019, False)
        extra = extra_candidate_offsets(cfg.vmax_m_s, cfg.dt_s, cfg.directions, IEEE2019)
        self.center_token = len(coarse) + 1
        self.coarse_count = len(coarse) + 2
        self.offsets = np.vstack((np.zeros((1, 2)), coarse, np.full((1, 2), np.nan), extra))
        self.size = len(self.offsets)

    def ids(self, record: dict) -> np.ndarray:
        if len(record["q"]) not in (self.coarse_count, self.size):
            raise ValueError("Native candidate order changed; movement-token mapping needs re-audit")
        # These are the full generator's stable semantic tokens, not positions
        # in a variable filtered list. Masking occurs only after this mapping.
        return np.arange(len(record["q"]), dtype=np.int64)

    def verify(self, record: dict, observation: PolicyObservation):
        ids = self.ids(record)
        actual = np.asarray(record["q"]) - observation.q
        fixed = ids != self.center_token
        if not np.allclose(actual[fixed], self.offsets[ids[fixed]], rtol=0, atol=1e-11):
            raise ValueError("Physical movement tokens no longer match native generator positions")
        cfg = observation.cfg
        toward = np.asarray(cfg.center_xy) - observation.q
        distance = float(np.linalg.norm(toward))
        expected = toward if distance <= cfg.vmax_m_s * cfg.dt_s else toward / distance * cfg.vmax_m_s * cfg.dt_s
        if not np.allclose(actual[self.center_token], expected, rtol=0, atol=1e-11):
            raise ValueError("Towards-centre token mismatch")


class SearchPolicy:
    """Beam, UCT-MCTS, or categorical CEM with deterministic work budgets.

    ``ubar`` and ``ebar`` must come from full EACEG *training* missions (clear
    fraction and mean J/slot). They are mandatory rather than guessed defaults.
    UCT values are divided by KMAX, a fixed bound on clear-slot utility.
    """
    def __init__(self, method: str, config: dict, rng_seed: int = 0,
                 ubar: float | None = None, ebar: float | None = None):
        if method not in ("beam", "mcts", "cem"):
            raise ValueError(f"Unknown search method: {method}")
        if ubar is None or ebar is None or not np.isfinite([ubar, ebar]).all() or not 0 <= ubar <= 1 or ebar <= 0:
            raise ValueError("Provide train-calibrated ubar in [0,1] and positive ebar")
        self.method = method
        self.config = copy.deepcopy(config)
        self.ubar, self.ebar = float(ubar), float(ebar)
        self.horizon = int(config.get("horizon", 3))
        if self.horizon < 1:
            raise ValueError("horizon must be positive")
        for name, default in (("width", 2), ("simulations", 16), ("population", 32), ("iters", 2)):
            if int(config.get(name, default)) < 1:
                raise ValueError(f"{name} must be positive")
        self.rng = np.random.default_rng(rng_seed)

    def state_dict(self) -> dict:
        return dict(method=self.method, config=copy.deepcopy(self.config), ubar=self.ubar,
                    ebar=self.ebar, rng=copy.deepcopy(self.rng.bit_generator.state))

    def load_state_dict(self, state: dict):
        if any(state[k] != getattr(self, k) for k in ("method", "config", "ubar", "ebar")):
            raise ValueError("Search checkpoint protocol mismatch")
        self.rng.bit_generator.state = copy.deepcopy(state["rng"])

    def _view(self, node: _Node) -> PolicyObservation:
        offset = node.slot - self._root_obs.slot
        current = self._root_obs.current if offset == 0 else _ProjectedCurrent(self._root_obs.current, offset)
        return replace(self._root_obs, q=node.q, remaining_j=node.remaining,
                       heading_rad=node.heading, slot=node.slot,
                       past_clear_slots=self._root_obs.past_clear_slots + node.clear, current=current)

    def _record(self, node: _Node):
        self._counts["candidate_calls"] += 1
        record = candidate_record(self._view(node))
        self._counts["candidates_generated"] += len(record["q"])
        self._counts["feasible_generated"] += int(np.count_nonzero(record["feasible"]))
        return record

    def _terminal(self, node: _Node) -> bool:
        if node.slot >= KMAX:
            return True
        cfg = self._root_obs.cfg
        # A physically affordable in-domain native hover is a sufficient witness
        # of nonterminal status. Near depletion use the actual native candidates;
        # no approximate power minimum decides terminal status.
        if node.remaining >= self._hover_energy:
            return False
        if node.remaining < self._energy_lower_bound:
            return True
        r = native_candidates(node.q, node.remaining, node.heading, cfg, IEEE2019)
        self._counts["terminal_candidate_checks"] += 1
        if r["feasible"].any():
            return False
        r = native_candidates(node.q, node.remaining, node.heading, cfg, IEEE2019, dense=True)
        self._counts["terminal_candidate_checks"] += 1
        return not bool(r["feasible"].any())

    def utility(self, node: _Node) -> float:
        tail = 0 if self._terminal(node) else min(KMAX - node.slot, floor(node.remaining / self.ebar))
        return float(node.clear + self.ubar * tail)

    @staticmethod
    def _child(node: _Node, record: dict, index: int) -> _Node:
        remaining = node.remaining - float(record["E"][index])
        if remaining < 0 or not bool(record["feasible"][index]):
            raise ValueError("Planner tried an infeasible branch")
        return _Node(
            np.asarray(record["q"][index], dtype=float).copy(), remaining,
            float(record["angle"][index]) if record["d"][index] > 1e-10 else node.heading,
            node.slot + 1, node.clear + int(record["candidate_predicted_blockage"][index] == 0),
            node.actions + (int(index),),
        )

    def act(self, observation: PolicyObservation, rng: np.random.Generator | None = None) -> dict:
        self._root_obs = observation
        self._hover_energy = float(IEEE2019.power(0.0)) * observation.cfg.dt_s
        self._energy_lower_bound = _slot_energy_lower_bound(observation.cfg)
        self._counts = dict(candidate_calls=0, candidates_generated=0, feasible_generated=0,
                            terminal_candidate_checks=0, branches_generated=0)
        root = _Node(np.asarray(observation.q).copy(), float(observation.remaining_j),
                     float(observation.heading_rad), int(observation.slot))
        record = self._record(root)
        rng = self.rng if rng is None else rng
        if observation.slot >= KMAX or not record["feasible"].any():
            record.update(selected=None, search_metadata=dict(self._counts, terminal=True))
            return record
        if self.method == "beam":
            winner, details = self._beam(root, record)
        elif self.method == "mcts":
            winner, details = self._mcts(root, record, rng)
        else:
            winner, details = self._cem(root, record, rng)
        if winner.first is None or not record["feasible"][winner.first]:
            raise AssertionError("Search failed to return a physical root action")
        record.update(selected=int(winner.first), search_metadata=dict(
            self._counts, **details, method=self.method, fixed_work=True,
            selected_branch_proxy=self.utility(winner), selected_branch_actions=list(winner.actions),
            ubar=self.ubar, ebar=self.ebar, forecast="native_cumulative_rigid_advection",
            tie_break="utility within 1e-10, then canonical action sequence",
        ))
        return record

    __call__ = act

    def _beam(self, root, root_record):
        width = int(self.config.get("width", 2))
        frontier = [root]
        expanded = 0
        terminal_retained = 0
        for depth in range(self.horizon):
            children = []
            for node in frontier:
                if self._terminal(node):
                    children.append(node)
                    terminal_retained += 1
                    continue
                record = root_record if depth == 0 else self._record(node)
                ids = np.flatnonzero(record["feasible"])
                expanded += 1
                children.extend(self._child(node, record, int(j)) for j in ids)
                self._counts["branches_generated"] += len(ids)
            if not children:
                raise AssertionError("Nonterminal beam lost every branch")
            values = [self.utility(n) for n in children]
            indices = _top_indices(values, [n.actions for n in children], width)
            frontier = [children[i] for i in indices]
            if all(self._terminal(n) for n in frontier):
                break
        values = [self.utility(n) for n in frontier]
        winner = frontier[_best_index(values, [n.actions for n in frontier])]
        return winner, dict(expanded_nodes=expanded, terminal_branches_retained=terminal_retained,
                            width=width, horizon=self.horizon, completed_depth=len(winner.actions))

    def _mcts(self, root, root_record, rng):
        simulations = int(self.config.get("simulations", 16))
        c = float(self.config.get("uct_c", sqrt(2)))
        widening = float(self.config.get("widening_scale", 2.0))
        exponent = float(self.config.get("widening_exponent", 0.5))
        if c < 0 or widening <= 0 or not 0 < exponent <= 1:
            raise ValueError("Invalid UCT/progressive widening parameters")
        # One new tree edge per simulation; rollout policies are uniformly
        # random over all physically feasible native points, including blocked.
        tree = [dict(node=root, visits=0, total=0.0, children=[], record=root_record,
                     order=rng.permutation(np.flatnonzero(root_record["feasible"])), expanded=0)]
        rollout_steps = 0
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
                    tree.append(dict(node=child, visits=0, total=0.0, children=[], record=None,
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
            leaf = entry["node"]
            while len(leaf.actions) < self.horizon and not self._terminal(leaf):
                record = self._record(leaf)
                ids = np.flatnonzero(record["feasible"])
                if not len(ids):
                    break
                leaf = self._child(leaf, record, int(rng.choice(ids)))
                self._counts["branches_generated"] += 1
                rollout_steps += 1
            value = self.utility(leaf) / KMAX
            for index in path:
                tree[index]["visits"] += 1
                tree[index]["total"] += value
        children = tree[0]["children"]
        # Root decision is by most visits, not by the largest sampled payoff.
        winner_id = min(children, key=lambda j: (-tree[j]["visits"], tree[j]["node"].actions))
        summary = [dict(action=int(tree[j]["node"].first), visits=tree[j]["visits"],
                        mean_proxy=KMAX * tree[j]["total"] / tree[j]["visits"]) for j in children]
        return tree[winner_id]["node"], dict(simulations=simulations, tree_nodes=len(tree),
            root_actions_visited=len(children), root_children=summary, rollout_steps=rollout_steps,
            selected_root_mean_proxy=KMAX * tree[winner_id]["total"] / tree[winner_id]["visits"],
            horizon=self.horizon, uct_scale=float(KMAX), rollout_policy="uniform_physical_feasible")

    def _cem(self, root, root_record, rng):
        population = int(self.config.get("population", 32))
        iters = int(self.config.get("iters", 2))
        fraction = float(self.config.get("elite_fraction", 0.2))
        old_weight = float(self.config.get("smoothing_old_weight", 0.3))
        if not 0 < fraction <= 1 or not 0 < old_weight < 1:
            raise ValueError("CEM requires elite fraction in (0,1] and smoothing in (0,1)")
        tokens = MovementTokens(self._root_obs.cfg)
        tokens.verify(root_record, self._root_obs)
        probability = np.full((self.horizon, tokens.size), 1.0 / tokens.size)
        winner = None
        winner_value = -np.inf
        elite_count = max(1, ceil(population * fraction))
        sampled_steps = 0
        for _ in range(iters):
            leaves = []
            paths = []
            values = []
            for _ in range(population):
                node = root
                path = []
                for depth in range(self.horizon):
                    if self._terminal(node):
                        break
                    record = root_record if depth == 0 else self._record(node)
                    mapping = tokens.ids(record)
                    ids = np.flatnonzero(record["feasible"])
                    if not len(ids):
                        break
                    legal_tokens = mapping[ids]
                    weights = probability[depth, legal_tokens]
                    total = float(weights.sum())
                    if not total > 0 or not np.isfinite(total):
                        raise ValueError("CEM lost legal support")
                    local = int(rng.choice(len(ids), p=weights / total))
                    path.append(int(legal_tokens[local]))
                    node = self._child(node, record, int(ids[local]))
                    self._counts["branches_generated"] += 1
                    sampled_steps += 1
                value = self.utility(node)
                leaves.append(node)
                paths.append(tuple(path))
                values.append(value)
                if value > winner_value + TIE_ATOL or (
                    abs(value - winner_value) <= TIE_ATOL and (winner is None or node.actions < winner.actions)
                ):
                    winner, winner_value = node, value
            elites = _top_indices(values, paths, elite_count)
            for depth in range(self.horizon):
                chosen = [paths[j][depth] for j in elites if len(paths[j]) > depth]
                if chosen:
                    counts = np.bincount(chosen, minlength=tokens.size).astype(float)
                    empirical = counts / counts.sum()
                    probability[depth] = old_weight * probability[depth] + (1 - old_weight) * empirical
                    probability[depth] /= probability[depth].sum()
        if winner is None:
            raise AssertionError("CEM sampled no physical branch")
        return winner, dict(population=population, iterations=iters, elite_count=elite_count,
            sampled_sequences=population * iters, sampled_steps=sampled_steps, horizon=self.horizon,
            token_count=tokens.size, token_scheme="native_fixed_offsets_and_towards_center",
            approximation="categorical independent token marginals by depth; no action pruning")
