"""The two edited questions stay paired and have different targets."""

import tempfile
import unittest
from collections import Counter
from pathlib import Path

from benchmark.contrasts import SOURCE, RESULTS, analyze, compare, expand
from benchmark.experiment import load_e5


class ContrastTests(unittest.TestCase):
    def test_complete_pairs(self):
        data = expand()
        self.assertEqual(len(data.queries), 40)
        self.assertEqual(len(set.union(*data.relevant.values())), 40)
        for lang in ("uz", "en"):
            self.assertEqual(len({q[lang] for q in data.queries.values()}), 40)
        self.assertTrue(all(set(q) == {"uz", "en"} for q in data.queries.values()))

    def test_invalid_templates_and_targets(self):
        original = SOURCE.read_text()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.tsv"
            for old, new in [
                ("clarendon", "pershing"),
                ("clarendon", "missing"),
                ("{}", "no slot"),
                ("rhodes", "clarendon"),
            ]:
                path.write_text(original.replace(old, new, 1))
                with self.assertRaises(ValueError):
                    expand(path)

    def test_strict_ranking(self):
        self.assertEqual(compare({"a": 1, "b": 1}, "a", "b")["outcome"], "tie")
        tied = compare({"a": 1, "b": 0, "x": 1}, "a", "b")
        self.assertFalse(tied["first"])
        self.assertEqual(tied["outcome"], "win")
        self.assertEqual(tied["top"], "a,x")

    def test_full_corpus_vs_two_document_test(self):
        data = expand()
        stats, details = analyze(data, load_e5(RESULTS / "e5.tsv", data))
        self.assertEqual(len(stats), 12)
        self.assertEqual(
            Counter(r["id"] for r in details), dict.fromkeys(data.queries, 12)
        )
        self.assertTrue(
            all(r["first"] <= r["wins"] <= r["pairs"] - r["ties"] for r in stats)
        )
        uz = next(
            r
            for r in stats
            if r["query"] == "uz"
            and r["document"] == "en"
            and r["system"].startswith("E5")
        )
        self.assertEqual((uz["wins"], uz["first"]), (17, 14))

    def test_stale_scores_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "edited.tsv"
            path.write_text(
                SOURCE.read_text().replace("Oxford", "Oxford university", 1)
            )
            with self.assertRaises(ValueError):
                load_e5(RESULTS / "e5.tsv", expand(path))
