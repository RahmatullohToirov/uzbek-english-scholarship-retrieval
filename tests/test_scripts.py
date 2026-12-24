import tempfile
import unittest
from pathlib import Path

from benchmark.data import DATA, load
from benchmark.demo import build
from benchmark.experiment import DENSE, experiment, load_e5, rankings
from benchmark.orthography import CYRILLIC, RESTORED, latinize, script_data
from benchmark.scripts import script_report

SNAPSHOT = DATA.parent / "experiments/scripts/e5.tsv"


class ScriptTest(unittest.TestCase):
    def test_converter_preserves_other_text_and_handles_case(self):
        self.assertEqual(
            latinize("Ўқиш, АҚШда! Ғоя ва Ечим."), "Oʻqish, AQSHda! Gʻoya va Yechim."
        )
        self.assertEqual(
            latinize("санъат, ёрдам, қаерда, чет"), "sanʼat, yordam, qayerda, chet"
        )
        self.assertEqual(latinize("PhD 2026 · Oʻzbekiston"), "PhD 2026 · Oʻzbekiston")
        self.assertEqual(latinize("Швеция"), "Shvesiya")

    def test_labels_and_corpus_are_held_fixed(self):
        base = load()
        script = script_data(base)
        self.assertIs(script.docs, base.docs)
        self.assertIs(script.relevant, base.relevant)
        self.assertNotEqual(base.digest, script.digest)
        for key, row in script.queries.items():
            self.assertNotIn(CYRILLIC, base.queries[key])
            self.assertEqual(row[RESTORED], latinize(row[CYRILLIC]))
            self.assertEqual(row["uz"], base.queries[key]["uz"])

    def test_text_changes_invalidate_saved_scores(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "example.tsv"
            raw = (DATA / "uz-cyrl.tsv").read_text()
            path.write_text(raw.replace("Оксфорд", "Тошкент"))
            with self.assertRaisesRegex(ValueError, "Mismatched"):
                load_e5(SNAPSHOT, script_data(load(), path))
            path.write_text(raw.replace("Оксфорд", "Oxford"))
            with self.assertRaisesRegex(ValueError, "Cyrillic-only"):
                script_data(load(), path)
            path.write_text(raw.replace("q01", "q99"))
            with self.assertRaisesRegex(ValueError, "match every"):
                script_data(load(), path)

    def test_lexical_zero_overlap_and_report(self):
        data = script_data(load())
        scores = load_e5(SNAPSHOT, data)
        for query, _, system, _, values in rankings(data, scores):
            if system != DENSE and query == CYRILLIC:
                self.assertEqual(set(values.values()), {0})
        summary, details = experiment(data, scores)
        self.assertEqual(len(summary), 18)
        self.assertEqual(len(details), 18 * len(data.queries))
        self.assertEqual(
            script_report(data, details), SNAPSHOT.with_name("summary.md").read_text()
        )

    def test_explorer_contains_every_ranking_and_preserves_ties(self):
        payload = build()
        self.assertEqual(len(payload["runs"]), 24)
        self.assertEqual(payload["docIds"], list(payload["docs"]))
        for direction in payload["runs"].values():
            self.assertEqual(set(direction), set(payload["models"]))
            for model in direction.values():
                self.assertEqual(model["items"].keys(), payload["questions"].keys())
                for item in model["items"].values():
                    ids = [
                        payload["docIds"][i]
                        for g in item["groups"]
                        for i in (g if isinstance(g, list) else [g])
                    ]
                    self.assertCountEqual(ids, list(payload["docs"]))
        raw = payload["runs"]["uz-Cyrl/en"]["Word BM25"]["items"]
        self.assertTrue(all(len(item["groups"]) == 1 for item in raw.values()))
