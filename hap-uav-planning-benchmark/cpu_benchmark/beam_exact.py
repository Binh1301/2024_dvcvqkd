"""Exact CPU Beam acceleration, without changing the frozen search module.

Every feasible native candidate receives the reference utility. Only selected
frontier nodes require Python objects/position copies. Actual terminal-check
counters may decrease: zero tails need no terminal certificate.
"""
from __future__ import annotations
import numpy as np
from hap_benchmark.environment import KMAX
from hap_benchmark.search import SearchPolicy, TIE_ATOL


def top_indices_exact(values, paths, count):
    """Reference sequential max/tolerance/lexicographic rule, vectorized.

    Sorting scores once is not equivalent for nontransitive tolerance ties.
    Recompute the remaining maximum each round; rank complete action tuples
    lexicographically once, retaining the ordering of short terminal paths.
    """
    values = np.asarray(values, dtype=np.float64)
    if values.ndim != 1 or len(paths) != len(values) or not np.isfinite(values).all():
        raise ValueError("Aligned finite utilities and action paths required")
    if count < 0:
        raise ValueError("Nonnegative frontier width required")
    if not len(values) or count == 0:
        return []
    lex_order = sorted(range(len(paths)), key=paths.__getitem__)
    lex_rank = np.empty(len(paths), dtype=np.int64)
    lex_rank[lex_order] = np.arange(len(paths), dtype=np.int64)
    active = np.ones(len(values), dtype=bool)
    output = []
    for _ in range(min(count, len(values))):
        maximum = float(np.max(values, where=active, initial=-np.inf))
        tied = np.flatnonzero(active & (values >= maximum - TIE_ATOL))
        best = int(tied[np.argmin(lex_rank[tied])])
        output.append(best)
        active[best] = False
    return output


def _utilities(policy, remaining, slots, clear, make_node):
    remaining = np.asarray(remaining, dtype=np.float64)
    slots = np.asarray(slots, dtype=np.int64)
    clear = np.asarray(clear, dtype=np.int64)
    tail = np.minimum(KMAX - slots, np.floor(remaining / policy.ebar))
    tail[(slots >= KMAX) | (remaining < policy._energy_lower_bound)] = 0.0
    # remaining < ebar implies floor(remaining/ebar)==0 independently of
    # terminal status. This shortcut never decides whether a node can expand.
    uncertain = (tail > 0) & (remaining < policy._hover_energy)
    for index in np.flatnonzero(uncertain):
        if policy._terminal(make_node(int(index))):
            tail[index] = 0.0
    # Separate binary64 multiplication/addition, as in scalar reference code.
    return clear.astype(np.float64) + policy.ubar * tail


def utility_exact(policy, node):
    """Scalar helper, also usable by another SearchPolicy subclass."""
    return float(_utilities(policy, [node.remaining], [node.slot], [node.clear], lambda _: node)[0])


def _node_values(policy, nodes):
    return _utilities(policy, [node.remaining for node in nodes],
                      [node.slot for node in nodes], [node.clear for node in nodes], nodes.__getitem__)


def _child_values(policy, parent, record, ids):
    remaining = parent.remaining - record["E"][ids]
    clear = parent.clear + (record["candidate_predicted_blockage"][ids] == 0).astype(np.int64)
    slots = np.full(len(ids), parent.slot + 1, dtype=np.int64)
    return _utilities(policy, remaining, slots, clear,
                      lambda local: policy._child(parent, record, int(ids[local])))


def exact_beam(policy, root, root_record):
    """Drop-in _beam(self,root,root_record), preserving full candidate scoring.

    Logical expansions, native generation and frontier decisions match reference
    Beam. Nodes are constructed only for selected or unresolved-terminal rows.
    """
    width = int(policy.config.get("width", 2))
    frontier = [root]
    expanded = terminal_retained = 0
    for depth in range(policy.horizon):
        blocks, values, paths, ends = [], [], [], []
        total = 0
        for node in frontier:
            if policy._terminal(node):
                blocks.append((node, None, None))
                values.append(_node_values(policy, [node]))
                paths.append(node.actions)
                total += 1
                ends.append(total)
                terminal_retained += 1
                continue
            record = root_record if depth == 0 else policy._record(node)
            ids = np.flatnonzero(record["feasible"])
            expanded += 1
            policy._counts["branches_generated"] += len(ids)
            if not len(ids):
                continue
            blocks.append((node, record, ids))
            values.append(_child_values(policy, node, record, ids))
            paths.extend(node.actions + (int(j),) for j in ids)
            total += len(ids)
            ends.append(total)
        if not total:
            raise AssertionError("Nonterminal beam lost every branch")
        score = np.concatenate(values)
        selected = top_indices_exact(score, paths, width)
        next_frontier = []
        for index in selected:
            block_index = int(np.searchsorted(ends, index, side="right"))
            begin = 0 if block_index == 0 else ends[block_index - 1]
            parent, record, ids = blocks[block_index]
            next_frontier.append(parent if record is None else policy._child(parent, record, int(ids[index - begin])))
        frontier = next_frontier
        # Same ordered, short-circuit terminal checks as the reference loop.
        if all(policy._terminal(node) for node in frontier):
            break
    values = _node_values(policy, frontier)
    winner = frontier[top_indices_exact(values, [node.actions for node in frontier], 1)[0]]
    return winner, dict(expanded_nodes=expanded, terminal_branches_retained=terminal_retained,
                        width=width, horizon=policy.horizon, completed_depth=len(winner.actions))


class ExactBeamPolicy(SearchPolicy):
    """Standalone exact Beam. The original SearchPolicy is untouched."""
    def __init__(self, config, rng_seed=0, ubar=None, ebar=None):
        super().__init__("beam", config, rng_seed, ubar, ebar)

    def _beam(self, root, root_record):
        return exact_beam(self, root, root_record)

    def utility(self, node):
        return utility_exact(self, node)
