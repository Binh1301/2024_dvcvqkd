"""Full counterfactual continuation by the unchanged original EACEG teacher."""

from dataclasses import dataclass
from time import perf_counter_ns
import numpy as np
from hap_uav_cvqkd.planning import eaceg as eaceg_proposed
from hap_uav_cvqkd.planning.baselines import IEEE2019
from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot
from .base_features import Observation
from hap_uav_cvqkd.io import array_sha
from hap_uav_cvqkd.qkd import terminal_key


@dataclass(frozen=True)
class RolloutState:
    observation: Observation
    prefix_q: np.ndarray
    prefix_energy: np.ndarray
    prefix_actual: np.ndarray

    def validate(self, cfg, horizon):
        self.observation.validate(cfg, horizon)
        k = self.observation.slot
        if (
            self.prefix_q.shape != (k + 1, 2)
            or self.prefix_energy.shape != (k + 1,)
            or self.prefix_actual.shape != (k + 1,)
            or self.prefix_energy[0] != 0
            or not np.isin(self.prefix_actual, [0, 1]).all()
        ):
            raise ValueError("Prefix must end at current state, without future history")
        np.testing.assert_array_equal(self.prefix_q[-1], self.observation.q)
        if int(np.sum(self.prefix_actual[1:] == 0)) != self.observation.past_clear_slots:
            raise ValueError("Causal signal history mismatch")
        if abs(self.prefix_energy.sum() + self.observation.remaining_j - cfg.energy_j) > 2e-6:
            raise ValueError("Prefix/remaining energy mismatch")


def state_from_native(arrays, slot):
    slot = int(slot)
    return RolloutState(
        Observation(
            arrays["q"][slot].copy(),
            float(arrays["remaining"][slot]),
            float(arrays["headings"][slot]),
            slot,
            int(np.sum(arrays["actual"][1 : slot + 1] == 0)),
        ),
        arrays["q"][: slot + 1].copy(),
        arrays["energy"][: slot + 1].copy(),
        arrays["actual"][: slot + 1].copy(),
    )


def apply_action(observation, record, index):
    if index is None or not record["feasible"][index]:
        raise ValueError("Feasible forced action required")
    energy = float(record["E"][index])
    remaining = observation.remaining_j - energy
    if remaining < 0:
        raise ValueError("Action exceeds remaining energy")
    q = record["q"][index].copy()
    heading = float(record["angle"][index]) if record["d"][index] > 1e-10 else observation.heading_rad
    return q, remaining, heading, energy


def full_rollout(state, record, action_index, masks, cfg, references, horizon=3000):
    """Common exogenous masks are read only, available to the offline teacher.

    First action is forced, then ORIGINAL EACEG uses only its current snapshot
    at every later decision. This oracle future is never an online feature.
    Actual link labels are evaluated after the complete branch path is frozen.
    """
    state.validate(cfg, horizon)
    if len(masks) < horizon + 1 or not record["eligible"][action_index]:
        raise ValueError("Resolved full cloud horizon and eligible action required")
    start = perf_counter_ns()
    k = state.observation.slot
    q_path = np.empty((horizon + 1, 2))
    energy_path = np.empty(horizon + 1)
    q_path[: k + 1] = state.prefix_q
    energy_path[: k + 1] = state.prefix_energy
    q, remaining, heading, energy = apply_action(state.observation, record, action_index)
    q_path[k + 1] = q
    energy_path[k + 1] = energy
    end = k + 1
    empty = np.zeros(masks.shape[1:])
    for slot in range(k + 1, horizon):
        current = BinaryCloudSnapshot(masks[slot], empty, slot * cfg.dt_s, cfg)
        r = eaceg_proposed.select_eaceg(q, remaining, heading, current, references)
        j = r["selected"]
        if j is None:
            break
        q, remaining, heading, energy = apply_action(Observation(q, remaining, heading, slot, 0), r, j)
        end = slot + 1
        q_path[end] = q
        energy_path[end] = energy
    q_path = q_path[: end + 1].copy()
    energy_path = energy_path[: end + 1].copy()
    snapshot = BinaryCloudSnapshot(masks[0], empty, 0.0, cfg)
    iy, ix = snapshot.indices(q_path)
    actual = masks[np.arange(end + 1), iy, ix].astype(np.uint8)
    np.testing.assert_array_equal(actual[: k + 1], state.prefix_actual)
    speed = np.linalg.norm(np.diff(q_path, axis=0), axis=1) / cfg.dt_s
    assert np.all(speed <= cfg.vmax_m_s + 1e-8)
    assert energy_path.sum() <= cfg.energy_j + 2e-6 and remaining >= 0
    np.testing.assert_allclose(energy_path[1:], cfg.dt_s * IEEE2019.power(speed), rtol=3e-13, atol=3e-9)
    rollout_ns = perf_counter_ns() - start
    start = perf_counter_ns()
    label, estimate, exposure = terminal_key(q_path, actual)
    key_ns = perf_counter_ns() - start
    info = dict(
        label_PE_key_bits=label,
        mission_slots=end,
        clear_slots=int(np.sum(actual[1:] == 0)),
        propulsion_energy_j=float(energy_path.sum()),
        remaining_energy_j=remaining,
        q_sha256=array_sha(q_path),
        actual_sha256=array_sha(actual),
        exposure_sha256=array_sha(exposure),
        rollout_ns=rollout_ns,
        full_mission_key_evaluation_ns=key_ns,
        teacher="unchanged original EACEG",
        horizon_truncated=False,
        key_evaluation=estimate,
    )
    return info, dict(q=q_path, energy=energy_path, actual=actual)
