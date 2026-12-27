"""Synthetic numeric contracts; no synthetic values are research observations."""

from pathlib import Path
import math
import tempfile
import unittest

import numpy as np
import torch

from hap_benchmark.ranknet import (
    Normalizer, RankNet, RankNetModel, SCHEMA, _atomic_torch, balanced_query_loss,
    calibrate_thresholds, load, ndcg5_b_linear, query_pairwise_loss,
)


class RankNetTests(unittest.TestCase):
    def test_train_only_normalization_and_missing_columns(self):
        x = np.tile(np.arange(32, dtype=np.float32), (3, 1))
        x[:, 2] = np.nan
        x[:, 0] = [0, 1, 2]
        normalizer = Normalizer.fit(x)
        before = normalizer.mean.copy()
        transformed = normalizer.transform(np.full((1, 32), 1e6, np.float32))
        np.testing.assert_array_equal(normalizer.mean, before)
        self.assertEqual(transformed.shape, (1, 64))
        self.assertTrue(np.isfinite(transformed).all())
        self.assertEqual(float(normalizer.mean[2]), 0)
        self.assertEqual(float(normalizer.scale[2]), 1)
        observed = normalizer.transform(x)
        self.assertTrue((observed[:, 34] == 1).all())
        self.assertTrue((observed[:, 2] == 0).all())

    def test_equal_query_not_equal_pair_weight(self):
        scores = torch.tensor([1.5, 0.0, 0.0, 0.2, 0.8], requires_grad=True)
        labels = torch.tensor([1, 0, 0, 1, 2])
        queries = torch.tensor([0, 0, 1, 1, 1])
        first = query_pairwise_loss(scores[:2], labels[:2])
        second = query_pairwise_loss(scores[2:], labels[2:])
        loss = balanced_query_loss(scores, labels, queries)
        torch.testing.assert_close(loss, (first + second) / 2)
        self.assertNotAlmostEqual(float(loss.detach()), float((first + 3 * second).detach() / 4))
        loss.backward()
        self.assertTrue(torch.isfinite(scores.grad).all())

    def test_all_tie_query_excluded(self):
        scores = torch.tensor([4.0, 5.0], requires_grad=True)
        self.assertIsNone(query_pairwise_loss(scores, torch.ones(2)))
        loss = balanced_query_loss(scores, torch.ones(2), torch.zeros(2))
        self.assertEqual(float(loss.detach()), 0)
        loss.backward()

    def test_ndcg_linear_informative_not_exponential(self):
        score, queries = ndcg5_b_linear(np.array([3, 2, 1, 0, 0]),
                                         np.array([0, 1, 4, 2, 2]), np.array([0, 0, 0, 1, 1]))
        expected = (1 / math.log2(3) + 4 / math.log2(4)) / (4 + 1 / math.log2(3))
        self.assertAlmostEqual(score, expected)
        self.assertEqual(queries, 1)

    def test_model_roundtrip_preserves_scores(self):
        torch.manual_seed(10)
        x = np.random.default_rng(32).normal(size=(11, 32)).astype(np.float32)
        x[0, 0] = np.nan
        norm = Normalizer.fit(x)
        model = RankNetModel(RankNet(), norm, {"seed": 10})
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "model.pt"
            _atomic_torch(path, dict(schema=SCHEMA, model=model.network.state_dict(), normalizer=norm.state_dict(), metadata=model.metadata))
            restored = load(path)
            np.testing.assert_array_equal(model.predict(x), restored.predict(x))

    def test_gate_calibration_ties_and_strict_margin(self):
        choices = calibrate_thresholds([0.1, 0.2, 0.3, 0.4])
        self.assertEqual([r["actual_override_fraction"] for r in choices], [0, 0.25, 0.5, 0.75, 1])
        self.assertEqual(choices[0]["threshold"], math.inf)
        with_ties = calibrate_thresholds([0.0, 0.0, 0.2, 0.2])
        self.assertEqual(with_ties[-1]["actual_override_fraction"], 0.5)
        self.assertEqual(with_ties[-1]["zero_margin_disagreements"], 2)
        self.assertTrue(all(r["actual_override_fraction"] == 0 for r in calibrate_thresholds([])))

    def test_resume_matches_uninterrupted_training(self):
        # A real, bounded archived-data fit verifies optimizer + order RNG
        # restoration; model predictions must be bit-identical after 3 epochs.
        from hap_benchmark.ranknet import train
        from hap_uav_cvqkd.learning.dataset import load_role
        with tempfile.TemporaryDirectory() as directory:
            direct, split = Path(directory) / "direct", Path(directory) / "split"
            train(direct, 48, max_epochs=3, patience=5)
            initial = train(split, 48, max_epochs=3, patience=5, max_new_epochs=1)
            self.assertEqual(initial["status"], "partial")
            finished = train(split, 48, max_epochs=3, patience=5)
            self.assertEqual(finished["status"], "ok")
            _, x = load_role("calibration")
            np.testing.assert_array_equal(load(direct).predict(x), load(split).predict(x))
            state_a = torch.load(direct / "checkpoint.pt", weights_only=True)
            state_b = torch.load(split / "checkpoint.pt", weights_only=True)
            torch.testing.assert_close(state_a["torch_rng"], state_b["torch_rng"], rtol=0, atol=0)
            for key in state_a["model"]:
                torch.testing.assert_close(state_a["model"][key], state_b["model"][key], rtol=0, atol=0)


if __name__ == "__main__":
    unittest.main()
