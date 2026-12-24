import itertools
import math
import unittest
from statistics import mean

from benchmark.metrics import METRICS, evaluate


class MetricsTest(unittest.TestCase):
    def test_perfect_ranking(self):
        self.assertEqual(
            evaluate({"a": 3, "b": 2, "c": 1}, {"a", "b"}),
            dict.fromkeys(METRICS, 1.0),
        )

    def test_cutoffs_and_second_relevant_item(self):
        scores = {i: -i for i in range(1, 15)}
        result = evaluate(scores, {5, 11})
        self.assertEqual(result["Hit@1"], 0)
        self.assertEqual(result["MRR@10"], 0.2)
        self.assertEqual(result["Recall@5"], 0.5)
        self.assertAlmostEqual(
            result["nDCG@10"], 1 / math.log2(6) / (1 + 1 / math.log2(3))
        )
        self.assertEqual(evaluate(scores, {11}), dict.fromkeys(METRICS, 0.0))

    def test_ties_match_exhaustive_permutations(self):
        # Check top, recall and DCG boundaries against explicit rankings.
        for before in (0, 3, 8):
            scores = {idx: 1 if idx < before else 0 for idx in range(before + 4)}
            positives = {before, before + 2}
            actual = evaluate(scores, positives)
            expected = []
            for tie in itertools.permutations(range(before, before + 4)):
                ranks = [before + i for i, doc in enumerate(tie, 1) if doc in positives]
                dcg = sum(1 / math.log2(r + 1) for r in ranks if r <= 10)
                expected.append(
                    (
                        float(1 in ranks),
                        1 / ranks[0] if ranks[0] <= 10 else 0,
                        sum(r <= 5 for r in ranks) / 2,
                        dcg / (1 + 1 / math.log2(3)),
                    )
                )
            for key, column in zip(METRICS, zip(*expected)):
                self.assertAlmostEqual(actual[key], mean(column))

    def test_all_tied_is_order_independent(self):
        scores = {i: 0 for i in range(24)}
        result = evaluate(scores, {0, 1})
        self.assertEqual(result, evaluate(scores, {21, 23}))
        self.assertAlmostEqual(result["Hit@1"], 2 / 24)
        self.assertAlmostEqual(result["Recall@5"], 5 / 24)

    def test_rejects_missing_labels_and_nonfinite_scores(self):
        for scores, labels in [
            ({"a": 0}, set()),
            ({"a": 0}, {"b"}),
            ({"a": math.nan}, {"a"}),
        ]:
            with self.assertRaises(ValueError):
                evaluate(scores, labels)
