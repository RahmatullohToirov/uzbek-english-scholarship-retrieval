import itertools
import math
import unittest
from statistics import fmean

from benchmark.data import Dataset
from benchmark.metrics import METRICS, evaluate
from benchmark.ties import audit, changed, strict_metrics
from benchmark.torchmetrics_check import compare, positive_ranks


class TieAuditTest(unittest.TestCase):
    def test_bounds_and_mean_match_all_permutations_across_cutoffs(self):
        groups = ((0, 1), (2, 3, 4, 5), (6,), (7,), (8, 9, 10, 11))
        scores = {doc: -i for i, group in enumerate(groups) for doc in group}
        for labels in ({1, 3, 4, 11}, {3, 9}, {10}):
            row = audit(scores, labels)
            permutations = itertools.product(
                *(itertools.permutations(g) for g in groups)
            )
            metrics = [
                strict_metrics(itertools.chain(*order), labels)
                for order in permutations
            ]
            for m in METRICS:
                values = [r[m] for r in metrics]
                self.assertAlmostEqual(row["lower"][m], min(values))
                self.assertAlmostEqual(row["expected"][m], fmean(values))
                self.assertAlmostEqual(row["upper"][m], max(values))

    def test_reversing_ids_can_hide_sensitivity(self):
        row = audit({"c": 0, "a": 0, "b": 0}, {"b"})
        self.assertEqual(row["ascending"], row["descending"])
        self.assertEqual(changed([row], "Hit@1"), 1)
        self.assertEqual(changed([row], "Recall@5"), 0)

    def test_groups_below_cutoff_do_not_change_any_metric(self):
        scores = {i: max(0, 10 - i) for i in range(15)}
        row = audit(scores, {2, 11})
        self.assertTrue(all(changed([row], m) == 0 for m in METRICS))

    def test_positive_ranks_keep_near_ties_separate(self):
        scores = {"a": 1.0, "b": 1.0 + 1e-9, "c": 0.0, "d": -1, "e": -1}
        levels = positive_ranks(scores)
        self.assertEqual(levels, {"a": 3, "b": 4, "c": 2, "d": 1, "e": 1})
        self.assertEqual(evaluate(scores, {"a", "e"}), evaluate(levels, {"a", "e"}))


class ComparisonTest(unittest.TestCase):
    data = Dataset(
        docs={"a": {"en": "alpha"}, "b": {"en": "beta"}},
        queries={"q": {"en": "xyz"}},
        relevant={"q": {"a"}},
        digest="fixture",
        directions=(("en", "en"),),
    )

    def test_count_each_ranking_once_even_when_both_orders_miss(self):
        def by_input(order, levels, relevant):
            self.assertEqual(levels, {"a": 1, "b": 1})
            return strict_metrics(order, relevant)

        total, mismatches, changes, errors = compare(self.data, None, by_input)
        self.assertEqual(total, 2)
        self.assertEqual(
            mismatches, {"Hit@1": 2, "MRR@10": 2, "Recall@5": 0, "nDCG@10": 2}
        )
        self.assertEqual(changes, mismatches)
        self.assertEqual(errors["Hit@1"], 0.5)

    def test_nonfinite_scores_cannot_pass(self):
        def invalid(order, levels, relevant):
            return dict.fromkeys(METRICS, math.nan)

        with self.assertRaisesRegex(ValueError, "Nonfinite"):
            compare(self.data, None, invalid)
