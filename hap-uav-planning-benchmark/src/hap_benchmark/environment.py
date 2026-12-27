"""Causal benchmark adapter around the unchanged native motion and key routines.

Only Environment owns a weather tape. Policies receive a detached current mask,
never a simulator, weather seed, threshold or future frame. Administrative
training slices do not call ``step`` with an artificial terminal flag.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
from typing import Any

import numpy as np

from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot
from hap_uav_cvqkd.energy import IEEE2019
from hap_uav_cvqkd.learning.rollout import apply_action
from hap_uav_cvqkd.planning.baselines import candidates
from hap_uav_cvqkd.qkd import terminal_key
from hap_uav_cvqkd.resources import config
from hap_uav_cvqkd.simulation.mission import validate

KMAX = 3000
STATE_DIM = 2507
FEATURE_DIM = 8


class ReadOnlySnapshot(BinaryCloudSnapshot):
    """Detached immutable current frame, retaining the native predictor type."""

    def __init__(self, mask, time_s, cfg):
        copied = np.array(mask, dtype=np.uint8, copy=True)
        if copied.shape != (50, 50) or not np.isin(copied, (0, 1)).all():
            raise ValueError("Expected a binary native 50x50 current mask")
        copied = np.frombuffer(copied.tobytes(), dtype=np.uint8).reshape(copied.shape)
        empty = np.frombuffer(np.zeros(copied.shape).tobytes(), dtype=float).reshape(copied.shape)
        super().__init__(copied, empty, time_s, cfg)
        object.__setattr__(self, "_locked", True)

    def __setattr__(self, name, value):
        if getattr(self, "_locked", False):
            raise AttributeError("Policy current snapshot is immutable")
        object.__setattr__(self, name, value)


@dataclass(frozen=True)
class PolicyObservation:
    q: np.ndarray
    remaining_j: float
    heading_rad: float
    slot: int
    past_clear_slots: int
    current: BinaryCloudSnapshot
    cfg: Any

    def __post_init__(self):
        q = np.array(self.q, dtype=float, copy=True)
        if q.shape != (2,) or not np.isfinite(q).all():
            raise ValueError("Finite two-dimensional position required")
        q = np.frombuffer(q.tobytes(), dtype=float)
        object.__setattr__(self, "q", q)
        if not np.isfinite([self.remaining_j, self.heading_rad]).all() or self.remaining_j < 0:
            raise ValueError("Invalid policy state")
        if not 0 <= self.past_clear_slots <= self.slot <= KMAX:
            raise ValueError("Invalid causal slot/history")


@dataclass(frozen=True)
class CandidateBatch:
    record: dict
    features: np.ndarray
    state: np.ndarray


def candidate_record(obs: PolicyObservation) -> dict:
    """Original ordered native actions and dense trigger, without Clear-first masking.

    This routine deliberately omits EACEG-specific KD-tree and ranking work.
    Generic planners are permitted every physically feasible candidate.
    """
    prediction = obs.current.predict_one_step()
    record = candidates(obs.q, obs.remaining_j, obs.heading_rad, obs.cfg, IEEE2019)

    def add_prediction(r):
        blocked = np.full(len(r["q"]), -1, dtype=np.int8)
        feasible = r["feasible"]
        if feasible.any():
            blocked[feasible] = prediction.sample_blockage(r["q"][feasible])
        r["candidate_predicted_blockage"] = blocked
        r["clear_feasible"] = feasible & (blocked == 0)
        return r

    record = add_prediction(record)
    coarse_feasible = int(record["feasible"].sum())
    coarse_clear = int(record["clear_feasible"].sum())
    dense = coarse_clear == 0
    if dense:
        record = add_prediction(candidates(obs.q, obs.remaining_j, obs.heading_rad, obs.cfg, IEEE2019, dense=True))
    record.update(
        canonical_id=np.arange(len(record["q"]), dtype=np.int64),
        dense_search_used=dense,
        dense_search=dense,
        coarse_feasible=coarse_feasible,
        coarse_clear=coarse_clear,
    )
    return record


def candidate_batch(obs: PolicyObservation) -> CandidateBatch:
    record = candidate_record(obs)
    cfg = obs.cfg
    dref, eref = IEEE2019.references(cfg)
    displacement = (record["q"] - obs.q) / (cfg.vmax_m_s * cfg.dt_s)
    # Invalid rows remain represented in canonical order and are masked by callers.
    features = np.column_stack((
        displacement,
        record["q"] / cfg.side_m,
        record["E"] / eref,
        record["candidate_predicted_blockage"],
        record["D"] / dref,
        (obs.remaining_j - record["E"]) / cfg.energy_j,
    )).astype(np.float32)
    state = np.r_[
        np.asarray(obs.current.mask).reshape(-1), obs.q / cfg.side_m,
        obs.remaining_j / cfg.energy_j, obs.slot / KMAX,
        np.cos(obs.heading_rad), np.sin(obs.heading_rad), obs.past_clear_slots / KMAX,
    ].astype(np.float32)
    if state.shape != (STATE_DIM,) or features.shape != (len(record["q"]), FEATURE_DIM):
        raise ValueError("Unexpected native observation shape")
    return CandidateBatch(record, features, state)


def observation_state(obs: PolicyObservation) -> dict:
    """Compact replay input: 313-byte mask and observed scalar state only."""
    return dict(
        schema="causal-observation-v1", mask_packed=np.packbits(obs.current.mask).tobytes(),
        q=obs.q.tolist(), remaining_j=float(obs.remaining_j), heading_rad=float(obs.heading_rad),
        slot=int(obs.slot), past_clear_slots=int(obs.past_clear_slots),
    )


def observation_from_state(state: dict, cfg=None) -> PolicyObservation:
    if state.get("schema") != "causal-observation-v1":
        raise ValueError("Unexpected observation replay schema")
    cfg = config() if cfg is None else cfg
    packed = np.frombuffer(state["mask_packed"], dtype=np.uint8)
    if len(packed) != 313:
        raise ValueError("Invalid packed native mask")
    mask = np.unpackbits(packed, count=2500).reshape(50, 50)
    current = ReadOnlySnapshot(mask, int(state["slot"]) * cfg.dt_s, cfg)
    return PolicyObservation(
        np.asarray(state["q"], float), float(state["remaining_j"]), float(state["heading_rad"]),
        int(state["slot"]), int(state["past_clear_slots"]), current, cfg,
    )


class Environment:
    """Own future truth; apply committed actions and evaluate full observed prefixes.

    ``max_steps`` exists only for explicitly labeled diagnostics. Production
    callers retain 3000 native slots. No minibatch boundary changes this value.
    """

    def __init__(self, tape, cfg=None, reward="terminal", alpha=1.0, *, max_steps=KMAX):
        self.cfg = config() if cfg is None else cfg
        if reward not in ("terminal", "potential", "incremental"):
            raise ValueError("Unknown mission reward")
        if not np.isfinite(alpha) or alpha <= 0:
            raise ValueError("Positive train-calibrated potential scale required")
        if type(max_steps) is not int or not 1 <= max_steps <= KMAX:
            raise ValueError("Invalid physical/diagnostic horizon")
        tape = np.asarray(tape)
        if tape.shape != (max_steps + 1, 50, 50) or tape.dtype != np.uint8:
            raise ValueError("Resolved uint8 tape through the complete requested horizon required")
        if not np.isin(tape, (0, 1)).all():
            raise ValueError("Unresolved cloud labels")
        self._tape = tape.view()
        self._tape.flags.writeable = False
        self._tape_hash = sha256(memoryview(np.ascontiguousarray(tape))).hexdigest()
        self.reward_mode, self.alpha, self.max_steps = reward, float(alpha), max_steps
        self.q = np.asarray(self.cfg.initial_xy, float).copy()
        self.remaining_j, self.heading_rad, self.slot, self.past_clear_slots = self.cfg.energy_j, 0.0, 0, 0
        self.qpath, self.energy, self.remaining, self.headings, self.selected = [self.q.copy()], [0.0], [self.remaining_j], [0.0], []
        self.actual = [self._sample(self.q, 0)]
        self._prefix_gbit, self._return, self.done, self.termination_reason = 0.0, 0.0, False, None
        self._final_info = None

    def _sample(self, q, slot):
        current = BinaryCloudSnapshot(self._tape[slot], None, slot * self.cfg.dt_s, self.cfg)
        return int(current.sample_blockage(np.asarray(q)[None])[0])

    def observation(self) -> PolicyObservation:
        return PolicyObservation(
            self.q, self.remaining_j, self.heading_rad, self.slot, self.past_clear_slots,
            ReadOnlySnapshot(self._tape[self.slot], self.slot * self.cfg.dt_s, self.cfg), self.cfg,
        )

    def arrays(self):
        return dict(q=np.asarray(self.qpath), energy=np.asarray(self.energy), remaining=np.asarray(self.remaining),
                    actual=np.asarray(self.actual, dtype=np.uint8), headings=np.asarray(self.headings),
                    selected=np.asarray(self.selected, dtype=np.int64))

    def _key(self):
        bits, estimate, moments = terminal_key(np.asarray(self.qpath), np.asarray(self.actual, dtype=np.uint8))
        return bits / 1e9, estimate, moments

    def _can_continue(self):
        # A native affordable in-domain hover is a sufficient feasibility witness.
        if self.remaining_j >= float(self.cfg.dt_s * IEEE2019.power(0.0)):
            return True
        return bool(candidate_record(self.observation())["feasible"].any())

    def step(self, record, index):
        if self.done:
            raise RuntimeError("Mission already terminated; terminal reward is issued once")
        if index is None:
            # Empty initial states have no actual transition and no terminal-key reward.
            if candidate_record(self.observation())["feasible"].any():
                raise ValueError("Policy declined an available native feasible action")
            self.done, self.termination_reason = True, "NO_FEASIBLE_ACTION"
            return self.observation(), 0.0, True, self._finish_info()
        index = int(index)
        if not 0 <= index < len(record["q"]) or not bool(record["feasible"][index]):
            raise ValueError("Selected action is not physically feasible")
        obs = self.observation()
        q, remaining, heading, used = apply_action(obs, record, index)
        speed = float(np.linalg.norm(q - self.q) / self.cfg.dt_s)
        if np.any(q < 0) or np.any(q > self.cfg.side_m) or speed > self.cfg.vmax_m_s + 1e-8:
            raise ValueError("Committed action violates native geography or speed")
        np.testing.assert_allclose(used, self.cfg.dt_s * IEEE2019.power(speed), rtol=3e-13, atol=3e-9)
        old_phi = self.alpha * self.past_clear_slots / KMAX if self.slot else 0.0
        self.q, self.remaining_j, self.heading_rad = q, remaining, heading
        self.slot += 1
        actual = self._sample(q, self.slot)
        self.past_clear_slots += int(actual == 0)
        self.qpath.append(q.copy()); self.energy.append(used); self.remaining.append(remaining)
        self.headings.append(heading); self.actual.append(actual); self.selected.append(index)
        if self.slot >= self.max_steps:
            self.done, self.termination_reason = True, "HORIZON_REACHED"
        elif not self._can_continue():
            self.done, self.termination_reason = True, "NO_FEASIBLE_ACTION"
        final_key = None
        estimate = None
        if self.done or self.reward_mode == "incremental":
            final_key, estimate, _ = self._key()
        if self.reward_mode == "incremental":
            reward = final_key - self._prefix_gbit
            self._prefix_gbit = final_key
        elif self.reward_mode == "potential":
            phi = 0.0 if self.done else self.alpha * self.past_clear_slots / KMAX
            reward = (final_key if self.done else 0.0) + phi - old_phi
        else:
            reward = final_key if self.done else 0.0
        self._return += float(reward)
        info = dict(actual_blocked=actual, energy_j=used, termination_reason=self.termination_reason)
        if self.done:
            info.update(self._finish_info(final_key, estimate))
        return self.observation(), float(reward), self.done, info

    def _finish_info(self, key_gbit=None, estimate=None):
        if self._final_info is not None:
            return dict(self._final_info)
        if key_gbit is None:
            key_gbit, estimate, _ = self._key()
        validate(self.arrays(), self.cfg)
        duration = self.slot * self.cfg.dt_s
        clear_s = self.past_clear_slots * self.cfg.dt_s
        self._final_info = dict(
            key_gbit=float(key_gbit), key_estimate=estimate, duration_s=duration, clear_s=clear_s,
            energy_j=float(np.sum(self.energy)), remaining_j=self.remaining_j,
            experienced_blockage=(self.slot - self.past_clear_slots) / self.slot if self.slot else None,
            usable_expected_symbols=self.past_clear_slots * 1e8,
            termination_reason=self.termination_reason, violations=0,
            diagnostic_horizon=self.max_steps != KMAX, reward_return_gbit=self._return,
        )
        return dict(self._final_info)

    def state_dict(self):
        return dict(
            schema="native-benchmark-environment-v1", tape_sha256=self._tape_hash, cfg=asdict(self.cfg),
            reward_mode=self.reward_mode, alpha=self.alpha, max_steps=self.max_steps,
            qpath=np.asarray(self.qpath).tolist(), energy=list(map(float, self.energy)),
            remaining=list(map(float, self.remaining)), headings=list(map(float, self.headings)),
            actual=list(map(int, self.actual)), selected=list(map(int, self.selected)),
            prefix_gbit=self._prefix_gbit, reward_return=self._return, done=self.done,
            termination_reason=self.termination_reason, final_info=self._final_info,
        )

    def load_state_dict(self, state):
        if state.get("schema") != "native-benchmark-environment-v1" or state["tape_sha256"] != self._tape_hash:
            raise ValueError("Resume requires the identical environment tape")
        if state["cfg"] != asdict(self.cfg) or state["reward_mode"] != self.reward_mode or state["alpha"] != self.alpha or state["max_steps"] != self.max_steps:
            raise ValueError("Resume configuration identity mismatch")
        self.qpath = [np.asarray(q, float) for q in state["qpath"]]
        self.energy, self.remaining, self.headings = list(state["energy"]), list(state["remaining"]), list(state["headings"])
        self.actual, self.selected = list(state["actual"]), list(state["selected"])
        self.slot = len(self.qpath) - 1
        if not (len(self.actual) == len(self.remaining) == len(self.energy) == len(self.headings) == self.slot + 1 and len(self.selected) == self.slot):
            raise ValueError("Resume path length mismatch")
        validate(self.arrays(), self.cfg)
        if any(self._sample(q, k) != self.actual[k] for k, q in enumerate(self.qpath)):
            raise ValueError("Resume arrival history mismatch")
        self.q, self.remaining_j, self.heading_rad = self.qpath[-1].copy(), float(self.remaining[-1]), float(self.headings[-1])
        self.past_clear_slots = int(np.sum(np.asarray(self.actual[1:]) == 0))
        self._prefix_gbit, self._return = float(state["prefix_gbit"]), float(state["reward_return"])
        self.done, self.termination_reason, self._final_info = bool(state["done"]), state["termination_reason"], state["final_info"]
