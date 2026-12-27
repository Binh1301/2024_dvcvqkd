"""Scientific adapter contracts; synthetic unit fixtures are never benchmark data."""
from dataclasses import replace
import unittest

import numpy as np

from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot
from hap_uav_cvqkd.energy import IEEE2019
from hap_uav_cvqkd.planning.eaceg import select_eaceg
from hap_uav_cvqkd.resources import config
from hap_uav_cvqkd.simulation.mission import run

from hap_benchmark.environment import (
    Environment, FEATURE_DIM, STATE_DIM, candidate_batch, candidate_record,
    observation_from_state, observation_state,
)
from hap_benchmark.scenario import historical_exclusions, projected_weights, validate_seed


class EnvironmentTests(unittest.TestCase):
    def tape(self, count=9):
        rng = np.random.default_rng(4721)
        # All-clear current allows cheap coarse actions; later truth differs.
        tape = np.zeros((count, 50, 50), np.uint8)
        tape[4:] = (rng.random((count - 4, 50, 50)) < .4).astype(np.uint8)
        return tape

    def test_candidate_and_dense_native_identity(self):
        for blocked in (0, 1):
            env = Environment(np.full((3, 50, 50), blocked, np.uint8), max_steps=2)
            obs = env.observation()
            batch = candidate_batch(obs)
            native = select_eaceg(obs.q, obs.remaining_j, obs.heading_rad, obs.current)
            for name in ("q", "E", "D", "d", "angle", "feasible", "candidate_predicted_blockage"):
                np.testing.assert_array_equal(batch.record[name], native[name])
            self.assertEqual(batch.record["dense_search_used"], bool(blocked))
            self.assertEqual(batch.state.shape, (STATE_DIM,))
            self.assertEqual(batch.features.shape, (len(native["q"]), FEATURE_DIM))
            # Generic policies retain blocked physical actions.
            self.assertGreater(int(batch.record["feasible"].sum()), 0)

    def test_snapshot_detached_and_immutable(self):
        tape = self.tape()
        env = Environment(tape, max_steps=8)
        obs = env.observation()
        tape[0] = 1
        self.assertFalse(obs.current.mask.any())
        with self.assertRaises(ValueError): obs.current.mask[0, 0] = 1
        with self.assertRaises(ValueError): obs.current.mask.flags.writeable = True
        with self.assertRaises(AttributeError): obs.current.mask = np.ones((50, 50))
        with self.assertRaises(ValueError): obs.q[0] = 1
        self.assertFalse(hasattr(obs, "seed"))
        self.assertFalse(hasattr(obs, "tape"))

    def test_replay_regenerates_all_candidates_bit_exact(self):
        env = Environment(self.tape(), max_steps=8)
        obs = env.observation()
        state = observation_state(obs)
        self.assertEqual(len(state["mask_packed"]), 313)
        restored = observation_from_state(state, obs.cfg)
        first, second = candidate_batch(obs), candidate_batch(restored)
        np.testing.assert_array_equal(first.state, second.state)
        np.testing.assert_array_equal(first.features, second.features)
        for key in first.record:
            if isinstance(first.record[key], np.ndarray):
                np.testing.assert_array_equal(first.record[key], second.record[key])
            else: self.assertEqual(first.record[key], second.record[key])

    def test_causal_tail_replacement_preserves_first_candidates(self):
        first = self.tape()
        second = first.copy()
        second[1:] = 1 - second[1:]
        a = candidate_batch(Environment(first, max_steps=8).observation())
        b = candidate_batch(Environment(second, max_steps=8).observation())
        np.testing.assert_array_equal(a.state, b.state)
        np.testing.assert_array_equal(a.features, b.features)
        np.testing.assert_array_equal(a.record["feasible"], b.record["feasible"])

    def test_native_complete_diagnostic_path_and_terminal_reward(self):
        tape = self.tape()
        native, _ = run("EACEG", tape, horizon=8)
        env = Environment(tape, max_steps=8)
        rewards = []
        for _ in range(8):
            obs = env.observation()
            record = select_eaceg(obs.q, obs.remaining_j, obs.heading_rad, obs.current)
            _, reward, done, info = env.step(record, record["selected"])
            rewards.append(reward)
        self.assertTrue(done)
        for name in ("q", "energy", "remaining", "actual", "selected"):
            np.testing.assert_array_equal(env.arrays()[name], native[name])
        self.assertEqual(sum(rewards), info["key_gbit"])
        self.assertEqual(info["clear_s"], info["duration_s"] * (1 - info["experienced_blockage"]))
        with self.assertRaises(RuntimeError): env.step(record, record["selected"])

    def test_all_rewards_telescope_without_fake_batch_terminal(self):
        tape = self.tape()
        terminal = None
        for mode in ("terminal", "potential", "incremental"):
            env = Environment(tape, reward=mode, alpha=2.7, max_steps=8)
            rewards = []
            for slot in range(8):
                record = candidate_record(env.observation())
                choice = int(np.flatnonzero(record["feasible"])[0])
                _, reward, done, info = env.step(record, choice)
                rewards.append(reward)
                self.assertEqual(done, slot == 7)
            np.testing.assert_allclose(sum(rewards), info["key_gbit"], rtol=1e-14, atol=1e-14)
            if terminal is None: terminal = info["key_gbit"]
            self.assertEqual(terminal, info["key_gbit"])

    def test_resume_exact_suffix_and_identity_guard(self):
        tape = self.tape()
        first = Environment(tape, reward="potential", alpha=1.7, max_steps=8)
        for _ in range(3):
            record = candidate_record(first.observation())
            first.step(record, int(np.flatnonzero(record["feasible"])[0]))
        resumed = Environment(tape, reward="potential", alpha=1.7, max_steps=8)
        resumed.load_state_dict(first.state_dict())
        while not first.done:
            records = [candidate_record(env.observation()) for env in (first, resumed)]
            results = [env.step(record, int(np.flatnonzero(record["feasible"])[0])) for env, record in zip((first, resumed), records)]
            self.assertEqual(results[0][1:], results[1][1:])
        for key in first.arrays():
            np.testing.assert_array_equal(first.arrays()[key], resumed.arrays()[key])
        different = Environment(1 - tape, reward="potential", alpha=1.7, max_steps=8)
        with self.assertRaises(ValueError): different.load_state_dict(first.state_dict())

    def test_empty_physical_action_set_is_not_zero_key_failure(self):
        cfg = replace(config(), energy_j=0.0)
        env = Environment(np.zeros((3, 50, 50), np.uint8), cfg=cfg, max_steps=2)
        record = candidate_record(env.observation())
        self.assertFalse(record["feasible"].any())
        _, reward, done, info = env.step(record, None)
        self.assertTrue(done)
        self.assertEqual(reward, 0)
        self.assertEqual(info["key_gbit"], 0)
        self.assertEqual(info["duration_s"], 0)

    def test_final_affordable_action_issues_terminal_once(self):
        cfg = replace(config(), energy_j=float(IEEE2019.power(0.0)))
        env = Environment(np.zeros((3, 50, 50), np.uint8), cfg=cfg, max_steps=2)
        record = candidate_record(env.observation())
        _, reward, done, info = env.step(record, 0)
        self.assertTrue(done)
        self.assertEqual(info["termination_reason"], "NO_FEASIBLE_ACTION")
        self.assertEqual(reward, info["key_gbit"])

    def test_seed_guards_and_projected_weights(self):
        seeds, _ = historical_exclusions()
        for seed in seeds:
            with self.assertRaises(ValueError): validate_seed(seed)
        validate_seed(2**80 + 12345)
        weights = projected_weights()
        np.testing.assert_allclose(weights.sum(), 1.0, rtol=0, atol=1e-14)
        self.assertTrue(np.any(weights == 0))


if __name__ == "__main__":
    unittest.main()
