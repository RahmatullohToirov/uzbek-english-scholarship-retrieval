import json
import tempfile
import unittest
from pathlib import Path

from benchmark.data import load
from benchmark.exchange import export, score
from benchmark.experiment import experiment, rankings


class ExchangeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "uz-en"
        export(self.folder, "uz", "en")
        self.file = self.folder / "predictions.json"
        self.data = load()
        self.scores = {
            i: row
            for q, d, model, i, row in rankings(self.data)
            if (q, d, model) == ("uz", "en", "Trigram BM25")
        }

    def test_only_selected_language_and_no_display_title(self):
        queries = (self.folder / "queries.jsonl").read_text().splitlines()
        documents = (self.folder / "corpus.jsonl").read_text().splitlines()
        qrels = (self.folder / "qrels/test.tsv").read_text().splitlines()
        self.assertEqual(len(queries), len(self.data.queries))
        self.assertEqual(len(documents), len(self.data.docs))
        self.assertEqual(len(qrels), 1 + sum(map(len, self.data.relevant.values())))
        for raw in queries:
            q = json.loads(raw)
            self.assertEqual(set(q), {"_id", "text"})
            self.assertEqual(q["text"], self.data.queries[q["_id"]]["uz"])
        for raw in documents:
            doc = json.loads(raw)
            self.assertEqual(doc["title"], "")
            self.assertEqual(doc["text"], self.data.docs[doc["_id"]]["en"])

    def test_bilingual_export_and_manifest(self):
        for view in ("en+uz", "uz+en"):
            folder = self.folder.parent / view
            export(folder, "uz-Cyrl", view)
            for line in (folder / "corpus.jsonl").read_text().splitlines():
                item = json.loads(line)
                doc = self.data.docs[item["_id"]]
                self.assertEqual(
                    item["text"], "\n".join(doc[x] for x in view.split("+"))
                )
                self.assertEqual(item["title"], "")
            self.file.write_text(json.dumps(self.scores))
            self.assertEqual(score(folder, self.file)["condition"]["corpus"], view)
            manifest = folder / "condition.json"
            manifest.write_text(manifest.read_text().replace(view, "en"))
            with self.assertRaisesRegex(ValueError, "stale"):
                score(folder, self.file)

    def test_reimport_matches_internal_retriever(self):
        self.file.write_text(json.dumps(self.scores))
        observed = score(self.folder, self.file)
        summary, _ = experiment(self.data)
        self.assertEqual(observed["mean"], summary["uz", "en", "Trigram BM25"])
        self.assertEqual(observed["per_query"].keys(), self.data.queries.keys())

    def test_no_imputation_or_silent_duplicates(self):
        row = self.scores["q01"]
        for value in [None, False, "1", float("inf"), float("nan")]:
            row["kth"] = value
            self.file.write_text(json.dumps(self.scores))
            with self.assertRaisesRegex(ValueError, "finite"):
                score(self.folder, self.file)
        row.pop("kth")
        self.file.write_text(json.dumps(self.scores))
        with self.assertRaisesRegex(ValueError, "one score"):
            score(self.folder, self.file)
        self.file.write_text('{"q01": {}, "q01": {}}')
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            score(self.folder, self.file)
        self.file.write_text("{}")
        with self.assertRaisesRegex(ValueError, "query IDs"):
            score(self.folder, self.file)
