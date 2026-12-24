import itertools
import unittest
from dataclasses import replace
from statistics import fmean

from benchmark.bilingual import (
    FUSED,
    JOINED,
    MEAN,
    QUERIES,
    REVERSE,
    RRF_K,
    SYSTEMS,
    VIEWS,
    bilingual_data,
    combine,
    fuse,
    passages,
    rank_votes,
    rankings,
)
from benchmark.data import DATA, load
from benchmark.experiment import DENSE, load_e5
from benchmark.metrics import score_groups
from benchmark.orthography import script_data
from benchmark.stability import audit


class CombinationTest(unittest.TestCase):
    def test_tie_votes_match_exhaustive_permutations(self):
        values = {"a": 6, "b": 2, "c": 2, "d": 2, "e": 0}
        orders = ["a" + "".join(p) + "e" for p in itertools.permutations("bcd")]
        votes = rank_votes(values)
        for key in values:
            self.assertAlmostEqual(
                votes[key], fmean(1 / (RRF_K + s.index(key) + 1) for s in orders)
            )

    def test_flat_view_never_breaks_a_tie(self):
        scores = {"b": 0.3, "z": 0.1, "a": 0.3}
        flat = dict.fromkeys(reversed(scores), 0)
        self.assertEqual(score_groups(fuse(flat, scores)), [("a", "b"), ("z",)])
        self.assertEqual(fuse(flat, scores), fuse(scores, flat))
        self.assertEqual(len(score_groups(fuse(flat, flat))), 1)

    def test_requires_complete_parallel_ids(self):
        for view in [MEAN, FUSED]:
            with self.assertRaisesRegex(ValueError, "same programs"):
                combine(view, lambda lang: {lang: 1})
        with self.assertRaisesRegex(ValueError, "finite"):
            fuse({"d": float("nan")}, {"d": 0.1})

    def test_mean_is_symmetric_and_uses_scores_before_ranking(self):
        a = {"x": 0.8, "y": 0.4}
        b = {"x": 0.2, "y": 0.5}
        for first, second in [(a, b), (b, a)]:
            views = {JOINED: first, REVERSE: second}
            self.assertEqual(combine(MEAN, views.get), {"x": 0.5, "y": 0.45})

    def test_only_selected_bodies_enter_passages(self):
        docs = {
            "key": {
                "en": "one",
                "uz": "ikki",
                "name": "secret",
                "source": "https://example.org",
            }
        }
        self.assertEqual(passages(docs, JOINED), {"key": "one\nikki"})
        self.assertEqual(passages(docs, REVERSE), {"key": "ikki\none"})
        with self.assertRaises(ValueError):
            passages(docs, "source")


class BilingualTest(unittest.TestCase):
    def test_ubuntu_controls_and_order_changes(self):
        root = DATA.parent / "experiments"
        data = bilingual_data()
        ubuntu = load_e5(root / "bilingual-ubuntu.tsv", data)
        for source, subset in [
            ("e5-ubuntu.tsv", load()),
            ("scripts-ubuntu.tsv", script_data(load())),
        ]:
            control = load_e5(root / source, subset)
            for key, values in control.items():
                self.assertEqual(ubuntu[key], values)

        changed, first, _ = audit(data, ubuntu, "uz")
        expected = {
            key
            for key in data.queries
            if score_groups(ubuntu["uz", JOINED, key])[0]
            != score_groups(ubuntu["uz", REVERSE, key])[0]
        }
        self.assertEqual(changed, expected)
        self.assertEqual(first.keys(), data.queries.keys())

    def test_full_rankings_without_judgments(self):
        data = bilingual_data()
        path = DATA.parent / "experiments/bilingual/e5.tsv"
        scores = load_e5(path, data)
        with self.assertRaisesRegex(ValueError, "Mismatched"):
            load_e5(path, load())
        cases = set()
        for q, key, model, rows in rankings(replace(data, relevant=None), scores):
            cases.add((q, key, model))
            self.assertEqual(set(rows), set(VIEWS))
            for view in VIEWS:
                self.assertEqual(rows[view].keys(), data.docs.keys())
            if model != DENSE:
                self.assertEqual(rows[JOINED], rows[REVERSE])
                self.assertEqual(rows[JOINED], rows[MEAN])
        self.assertEqual(cases, set(itertools.product(QUERIES, data.queries, SYSTEMS)))
