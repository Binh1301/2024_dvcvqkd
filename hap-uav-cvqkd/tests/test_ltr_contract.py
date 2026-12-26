from dataclasses import replace
from pathlib import Path
import tempfile, unittest
from unittest.mock import patch
import numpy as np
from xgboost import XGBRanker
from hap_uav_cvqkd.learning import io
from hap_uav_cvqkd.learning.features import context, admissible, feature_matrix, forecast, FEATURES
from hap_uav_cvqkd.planning.ltr_eaceg import select, highest, margin_choice
from hap_uav_cvqkd.learning.labels import grouped, relevance, tolerance_from_training
from hap_uav_cvqkd.learning.base_features import Observation, extract
from hap_uav_cvqkd.cloud.information import BinaryCloudSnapshot
from hap_uav_cvqkd.planning.baselines import IEEE2019
from hap_uav_cvqkd.planning import eaceg as eaceg_proposed


class Constant:
    def __init__(self):
        self.calls = 0

    def predict(self, x):
        self.calls += 1
        return np.zeros(len(x))


class Contract(unittest.TestCase):
    def setUp(self):
        self.cfg = io.CFG
        self.refs = IEEE2019.references(self.cfg)
        self.o = Observation(np.array([1000.0, 1000.0]), self.cfg.energy_j, 0.0, 0, 0)
        self.mask = np.zeros((50, 50), np.uint8)

    def snapshot(self, mask=None):
        return BinaryCloudSnapshot(self.mask if mask is None else mask, np.zeros((50, 50)), 0.0, self.cfg)

    def test_original_candidate_contract(self):
        c = self.snapshot()
        ctx = context(self.o, c, self.refs)
        native = eaceg_proposed.select_eaceg(self.o.q, self.o.remaining_j, 0.0, c, self.refs)
        for field in ["q", "E", "D", "feasible", "eligible", "candidate_predicted_blockage", "d_clear", "S"]:
            np.testing.assert_array_equal(ctx.record[field], native[field])

    def test_single_batch_and_constant_score_EACEG_tie(self):
        estimator = Constant()
        r = select(self.o, self.snapshot(), estimator, kind="rank")
        self.assertEqual(estimator.calls, 1)
        self.assertEqual(r["selected"], r["baseline_index"])
        self.assertGreater(r["d"][r["selected"]], 0.0)

    def test_hybrid_zero_margin_falls_back(self):
        estimator = Constant()
        r = select(self.o, self.snapshot(), estimator, kind="hybrid", threshold=0.0)
        self.assertFalse(r["AI_override"])
        self.assertEqual(r["selected"], r["baseline_index"])

    def test_hybrid_disabled_control_still_predicts(self):
        estimator = Constant()
        r = select(self.o, self.snapshot(), estimator, kind="hybrid", threshold=np.inf)
        self.assertEqual(estimator.calls, 1)
        self.assertEqual(r["selected"], r["baseline_index"])

    def test_empty_candidate_no_prediction(self):
        estimator = Constant()
        r = select(replace(self.o, remaining_j=0.0), self.snapshot(), estimator)
        self.assertIsNone(r["selected"])
        self.assertEqual(estimator.calls, 0)

    def test_policy1_hard_clear_policy2_all_physical(self):
        mask = np.ones((50, 50), np.uint8)
        mask[:, :25] = 0
        ctx = context(self.o, self.snapshot(mask), self.refs)
        one, two = admissible(ctx, 1), admissible(ctx, 2)
        self.assertGreater(len(two), len(one))
        self.assertTrue((ctx.record["candidate_predicted_blockage"][one] == 0).all())
        blocked = two[ctx.record["candidate_predicted_blockage"][two] == 1]
        self.assertGreater(len(blocked), 0)

    def test_permutation_invariant_action_and_features(self):
        ctx = context(self.o, self.snapshot(), self.refs)
        ids = admissible(ctx, 1)
        scores = np.sin(ids)
        a = highest(ctx, ids, scores)[0]
        permutation = np.random.default_rng(123).permutation(len(ids))
        b = highest(ctx, ids[permutation], scores[permutation])[0]
        self.assertEqual(a, b)
        x = feature_matrix(ctx, ids, horizon=5)
        y = feature_matrix(ctx, ids[permutation], horizon=5)
        np.testing.assert_array_equal(x[permutation], y)

    def test_first20_original_schema_identical(self):
        ctx = context(self.o, self.snapshot(), self.refs)
        ids = admissible(ctx, 1)
        expected = extract(
            self.o, ctx.current, ctx.prediction, ctx.record, ids, ctx.record["d_clear"], False, self.refs
        )
        np.testing.assert_array_equal(feature_matrix(ctx, ids, schema="original"), expected)

    def test_forecast_physical_shift_and_no_future(self):
        mask = np.zeros((50, 50), np.uint8)
        mask[:, 26:] = 1
        ctx = context(self.o, self.snapshot(mask), self.refs)
        ids = admissible(ctx, 2)
        a = feature_matrix(ctx, ids, horizon=10)
        unused_future = np.ones((10, 50, 50), np.uint8)
        unused_future[:] = 0
        b = feature_matrix(ctx, ids, horizon=10)
        np.testing.assert_array_equal(a, b)
        from hap_uav_cvqkd.cloud.geometry import cloud_intersection

        ray = cloud_intersection(ctx.record["q"][ids], self.cfg)
        expected = []
        for h in range(1, 11):
            back = (ray + np.array([5.0 * h, 0.0])) % 2000
            expected.append(
                mask[np.floor(back[:, 1] / 40).astype(int), np.floor(back[:, 0] / 40).astype(int)] == 0
            )
        np.testing.assert_array_equal(forecast(ctx, ids, 10)[0], np.mean(expected, axis=0))

    def test_physical_action_constraints(self):
        o = replace(self.o, q=np.array([0.0, 0.0]), remaining_j=130.0)
        r = select(o, self.snapshot(), Constant(), kind="rank", policy=2)
        j = r["selected"]
        self.assertTrue(r["feasible"][j])
        self.assertLessEqual(r["E"][j], o.remaining_j)
        self.assertLessEqual(r["d"][j], 35 + 1e-9)
        self.assertTrue(((r["q"][j] >= 0) & (r["q"][j] <= 2000)).all())

    def test_all_blocked_no_fabricated_Clear_distance(self):
        r = select(
            self.o, self.snapshot(np.ones((50, 50), np.uint8)), Constant(), kind="rank", return_features=True
        )
        self.assertTrue(np.isnan(r["feature_matrix"][:, 12]).all())
        self.assertTrue((r["feature_matrix"][:, 13] == 1).all())

    def test_hover_retained(self):
        ctx = context(self.o, self.snapshot(), self.refs)
        self.assertIn(0, admissible(ctx, 1))
        x = feature_matrix(ctx, np.array([0]))
        self.assertEqual(x[0, 28], 1.0)

    def test_no_target_in_features(self):
        self.assertEqual(len(FEATURES), 32)
        self.assertFalse(any("Q_bits" in f or "advantage" in f or "future_actual" in f for f in FEATURES))

    def test_invalid_history_rejected(self):
        with self.assertRaises(ValueError):
            select(replace(self.o, past_clear_slots=2), self.snapshot(), Constant())

    def test_excluded_seed_rejected(self):
        with self.assertRaises(ValueError):
            io.allow(next(iter(io.EXCLUDED)))

    def test_assessment_gate(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(io, "OUT", Path(directory)):
            with self.assertRaises(RuntimeError):
                io.allow(next(iter(io.ASSESSMENT)))

    def test_label_ordering_and_nonnegative_integer(self):
        t = dict(absolute_bits=1.0, relative=0.0)
        for strategy in ["A", "B"]:
            label = relevance([0, 10, 20, 20.5, 30], 20, strategy, t)
            self.assertTrue((label >= 0).all())
            self.assertTrue(np.all(np.diff(label) >= 0))
            self.assertEqual(label.dtype, np.int32)
        self.assertEqual(relevance([20.0], 20, "B", t)[0], 2)

    def test_qid_sort_and_alignment(self):
        rr = [
            dict(state_id="b", seed=2, coverage=20, slot=1, candidate_id=2, Q_bits=2, Q_EACEG_bits=1),
            dict(state_id="a", seed=1, coverage=20, slot=1, candidate_id=1, Q_bits=1, Q_EACEG_bits=1),
            dict(state_id="b", seed=2, coverage=20, slot=1, candidate_id=1, Q_bits=1, Q_EACEG_bits=1),
        ]
        x = np.array([[20], [10], [30]], np.float32)
        xx, y, qid, ordered, audit = grouped(rr, x, "A", dict(absolute_bits=0.01, relative=0.0))
        np.testing.assert_array_equal(qid, [0, 1, 1])
        np.testing.assert_array_equal(xx[:, 0], [10, 30, 20])
        self.assertEqual([r["candidate_id"] for r in ordered], [1, 1, 2])
        self.assertEqual(audit[0]["effective_pairs"], 0)
        self.assertEqual(audit[1]["effective_pairs"], 1)

    def test_query_mixing_rejected(self):
        rr = [
            dict(state_id="same", seed=s, coverage=20, slot=0, candidate_id=s, Q_bits=s, Q_EACEG_bits=1)
            for s in [1, 2]
        ]
        with self.assertRaises(ValueError):
            grouped(rr, np.zeros((2, 1)), "A", dict(absolute_bits=1, relative=0))

    def test_ranker_api_save_reload_and_fixed_seed(self):
        # Explicit toy unit fixture, never a research dataset, model or metric.
        x = np.tile(np.arange(4, dtype=np.float32), (2, 1)).reshape(-1, 1)
        y = np.tile([0, 20, 40, 60], 2)
        qid = np.repeat([0, 1], 4)
        params = dict(
            objective="rank:pairwise",
            n_estimators=3,
            max_depth=2,
            n_jobs=1,
            random_state=42,
            ndcg_exp_gain=False,
        )
        a = XGBRanker(**params)
        b = XGBRanker(**params)
        a.fit(x, y, qid=qid, eval_set=[(x, y)], eval_qid=[qid], verbose=False)
        b.fit(x, y, qid=qid, verbose=False)
        np.testing.assert_array_equal(a.predict(x), b.predict(x))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test_only.ubj"
            a.save_model(path)
            restored = XGBRanker()
            restored.load_model(path)
            np.testing.assert_array_equal(a.predict(x), restored.predict(x))


if __name__ == "__main__":
    unittest.main()
