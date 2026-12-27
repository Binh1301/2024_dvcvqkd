"""Algorithmic fixtures, not measurements of research performance."""
import copy
import unittest

import numpy as np
import torch

from hap_benchmark.neural import (
    CandidateNetwork, Learner, NStepAccumulator, TrainingSample, Transition,
    collate, deployment_actor, generalized_advantage, masked_distribution,
    nstep_advantage,
)


def sample(n=7, seed=3, one=False):
    rng = np.random.default_rng(seed)
    mask = np.ones(n, dtype=bool)
    if one:
        mask[:] = False
        mask[-1] = True
    elif n > 2:
        mask[1] = False
    return TrainingSample(rng.normal(size=11), rng.normal(size=(n, 8)), mask)


class NetworkTests(unittest.TestCase):
    def test_mask_pooling_padding_and_permutation(self):
        for dueling in (False, True):
            torch.manual_seed(9)
            net = CandidateNetwork(11, dueling=dueling)
            a, b = sample(), sample(13, seed=4)
            scores, value = net(*collate([a]))
            padded_scores, padded_value = net(*collate([a, b]))
            torch.testing.assert_close(scores[0], padded_scores[0, :len(a.mask)], rtol=2e-6, atol=2e-7)
            torch.testing.assert_close(value[0], padded_value[0], rtol=2e-6, atol=2e-7)
            perm = np.array([5, 3, 6, 1, 0, 4, 2])
            changed = TrainingSample(a.state, a.candidates[perm], a.mask[perm])
            perm_scores, perm_value = net(*collate([changed]))
            torch.testing.assert_close(scores[0, perm], perm_scores[0], rtol=2e-6, atol=2e-7)
            torch.testing.assert_close(value, perm_value, rtol=2e-6, atol=2e-7)
            # Excluded candidate features cannot affect pool/value or legal scores.
            altered = a.candidates.copy()
            altered[~a.mask] = 1e6
            other_scores, other_value = net(*collate([TrainingSample(a.state, altered, a.mask)]))
            torch.testing.assert_close(scores, other_scores, rtol=0, atol=0)
            torch.testing.assert_close(value, other_value, rtol=0, atol=0)

    def test_distribution_empty_and_single_action(self):
        scores = torch.tensor([[8., -4., 1.]])
        with self.assertRaises(ValueError):
            masked_distribution(scores, torch.zeros_like(scores, dtype=torch.bool))
        mask = torch.tensor([[False, True, False]])
        probabilities, logp, entropy = masked_distribution(scores, mask)
        torch.testing.assert_close(probabilities, torch.tensor([[0., 1., 0.]]))
        self.assertEqual(float(entropy), 0.)
        self.assertTrue(torch.isfinite(logp).all())
        for method in Learner.METHODS:
            learner = Learner(method, 11, seed=4)
            a = sample(one=True)
            self.assertEqual(learner.act(a, explore=True, epsilon=1.)[0], len(a.mask)-1)
            empty = TrainingSample(a.state, a.candidates, np.zeros(len(a.mask), dtype=bool))
            self.assertIsNone(learner.act(empty)[0])

    def test_dueling_valid_q_mean_equals_value(self):
        a = sample()
        q, value = CandidateNetwork(11, dueling=True)(*collate([a]))
        torch.testing.assert_close(q[0, a.mask.copy()].mean(), value[0], rtol=1e-5, atol=1e-7)

    def test_padding_256_and_exact_tie_canonical_action(self):
        a, large = sample(), sample(256)
        net = CandidateNetwork(11)
        first = net(*collate([a]))
        padded = net(*collate([a, large]))
        torch.testing.assert_close(first[0][0], padded[0][0, :len(a.mask)], rtol=2e-6, atol=2e-7)
        learner = Learner('ppo', 11, seed=20)
        with torch.no_grad():
            for param in learner.net.parameters():
                param.zero_()
        perm = np.arange(len(a.mask))[::-1]
        changed = TrainingSample(a.state, a.candidates[perm], a.mask[perm], a.canonical_ids[perm])
        self.assertEqual(learner.act(a)[0], int(perm[learner.act(changed)[0]]))

    def test_dense_candidate_set_not_pruned(self):
        dense = sample(14722)
        learner = Learner('dqn', 11, seed=9)
        output, _ = learner.net(*collate([dense]))
        self.assertEqual(tuple(output.shape), (1, 14722))
        self.assertEqual(int(torch.isfinite(output).sum()), int(dense.mask.sum()))
        result = learner.q_update([Transition(dense, 14721, 1., None, True)])
        self.assertTrue(np.isfinite(result['q_loss']))

    def test_sample_is_immutable(self):
        a = sample()
        with self.assertRaises(ValueError):
            a.candidates[0, 0] = 0


class ReturnTests(unittest.TestCase):
    def test_nstep_terminal_shortening_and_resume(self):
        a = sample()
        stream = NStepAccumulator(3)
        self.assertEqual(stream.append(Transition(a, 0, 1., a, False)), [])
        restored = NStepAccumulator(3)
        restored.load_state_dict(stream.state_dict())
        self.assertEqual(restored.append(Transition(a, 0, 2., a, False)), [])
        out = restored.append(Transition(a, 0, 3., a, False))
        self.assertEqual([x.reward for x in out], [6.])
        self.assertFalse(out[0].terminated)
        out = restored.append(Transition(a, 0, 4., None, True))
        self.assertEqual([x.reward for x in out], [9., 7., 4.])
        self.assertTrue(all(x.terminated for x in out))
        self.assertEqual(restored.state_dict()['pending'], [])

    def test_cutoff_retains_bootstrap_and_episode_resets(self):
        adv, ret = generalized_advantage([1., 2.], [0., 0.], [0., 8.], [False, False], lam=1.)
        np.testing.assert_array_equal(ret, [11., 10.])
        adv, ret = generalized_advantage([1., 2., 50.], [0., 0., 0.], [0., 9., 100.], [False, True, False], lam=1.)
        np.testing.assert_array_equal(ret, [3., 2., 150.])
        _, ret = nstep_advantage([1., 2.], [0., 0.], 8., [False, False])
        np.testing.assert_array_equal(ret, [11., 10.])


class LearnerTests(unittest.TestCase):
    def test_double_target_uses_online_selection_target_value(self):
        a = sample(3)
        learner = Learner('d3qn', 11, seed=2)
        class Fixed(torch.nn.Module):
            def __init__(self, scores):
                super().__init__()
                self.scores = torch.tensor([scores], dtype=torch.float32)
            def forward(self, state, features, mask):
                return self.scores.expand(len(state), -1).masked_fill(~mask, -torch.inf), torch.zeros(len(state))
        learner.net = Fixed([2., 999., 4.])
        learner.target = Fixed([20., 9999., 10.])
        target = learner._q_targets([Transition(a, 0, 5., a, False)])
        torch.testing.assert_close(target, torch.tensor([15.]))
        learner.method = 'dqn'
        torch.testing.assert_close(learner._q_targets([Transition(a, 0, 5., a, False)]), torch.tensor([25.]))

    def test_updates_finite_and_resume_exact_next_update(self):
        a, b = sample(), sample(9, seed=8)
        for method in sorted(Learner.METHODS):
            with self.subTest(method=method):
                learner = Learner(method, 11, seed=71, token_limit=10)
                transitions = [Transition(a, 0, -.5, b, False), Transition(b, 2, 3., None, True)]
                def update(agent):
                    if method in {'dqn', 'd3qn'}:
                        return agent.q_update(transitions)
                    if method == 'sac':
                        return agent.sac_update(transitions)
                    chosen = [agent.act(x) for x in [a, b]]
                    return agent.actor_critic_update([a, b], [x[0] for x in chosen], [x[1] for x in chosen],
                                                     [1., -.5], [1.2, -.8], ppo=(method=='ppo'))
                metrics = update(learner)
                self.assertTrue(all(np.isfinite(v) for v in metrics.values()))
                checkpoint = learner.state_dict()
                resumed = Learner(method, 11, seed=71, token_limit=10)
                resumed.load_state_dict(checkpoint)
                self.assertEqual(learner.act(a, explore=True), resumed.act(a, explore=True))
                original_metrics, resume_metrics = update(learner), update(resumed)
                self.assertEqual(original_metrics, resume_metrics)
                for key, value in learner.net.state_dict().items():
                    torch.testing.assert_close(value, resumed.net.state_dict()[key], rtol=0, atol=0)
                export = deployment_actor(learner)
                self.assertNotIn('optimizer', export)
                self.assertNotIn('q1', export)

    def test_sac_one_action_entropy_target_zero(self):
        a = sample(one=True)
        learner = Learner('sac', 11, seed=7)
        alpha = float(learner.alpha.detach())
        out = learner.sac_update([Transition(a, len(a.mask)-1, 1., a, False)])
        self.assertEqual(out['entropy'], 0.)
        self.assertEqual(out['target_entropy'], 0.)
        self.assertEqual(out['alpha'], alpha)

    def test_gradient_accumulation_preserves_batch_objective(self):
        a, b = sample(7), sample(9, seed=99)
        small, large = Learner('dqn', 11, seed=3, token_limit=10), Learner('dqn', 11, seed=3, token_limit=1000)
        data = [Transition(a, 0, 1., b, False), Transition(b, 0, 3., None, True)]
        x, y = small.q_update(data), large.q_update(data)
        self.assertAlmostEqual(x['q_loss'], y['q_loss'], places=6)
        for key, value in small.net.state_dict().items():
            torch.testing.assert_close(value, large.net.state_dict()[key], rtol=3e-5, atol=2e-7)


if __name__ == '__main__':
    unittest.main()
