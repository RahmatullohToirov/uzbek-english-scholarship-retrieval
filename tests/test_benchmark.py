import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from benchmark.data import DATA, DIRECTIONS, load
from benchmark.experiment import experiment, load_e5, save_e5
from benchmark.model_files import valid
from benchmark.report import chart, paired_interval, table
from benchmark.retrieval import BM25, trigrams, words

SNAPSHOT = DATA.parent / "results" / "e5.tsv"


class RetrievalTest(unittest.TestCase):
    def test_uzbek_apostrophes(self):
        variants = ("Oʻqish", "o’qish", "o‘qish", "o'qish", "oʼqish", "o`qish")
        for text in variants:
            self.assertEqual(words(text), ["o'qish"])
        self.assertEqual(words("‘Gʻoya’ va maʼno!"), ["g'oya", "va", "ma'no"])

    def test_bm25_rare_word_and_repetition(self):
        index = BM25(
            {"a": "student student", "b": "student grant", "c": "student course"}
        )
        scores = index.score("student grant")
        self.assertGreater(scores["b"], scores["a"])
        self.assertEqual(scores, index.score("student grant grant"))
        self.assertFalse(any(index.score("unseen").values()))

    def test_trigram_overlap_across_suffixes(self):
        docs = {"yes": "Oʻqishga", "no": "kitob"}
        self.assertEqual(BM25(docs).score("o'qish")["yes"], 0)
        result = BM25(docs, trigrams).score("o'qish")
        self.assertGreater(result["yes"], result["no"])

    def test_model_asset_validation(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fixture"
            digest = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
            self.assertFalse(valid(path, digest))
            path.write_bytes(b"abc")
            self.assertTrue(valid(path, digest))
            path.write_bytes(b"abcd")
            self.assertFalse(valid(path, digest))


class ExperimentTest(unittest.TestCase):
    def test_dataset_coverage(self):
        data = load()
        self.assertEqual(set.union(*data.relevant.values()), set(data.docs))
        self.assertTrue(any(len(labels) > 1 for labels in data.relevant.values()))
        for rows in (data.docs, data.queries):
            for lang in ("en", "uz"):
                self.assertEqual(len({row[lang] for row in rows.values()}), len(rows))

    def test_bad_labels_and_duplicate_ids(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "corpus.tsv").write_text(
                "id\tname\ten\tuz\tsource\na\tname\ten\tuz\thttps://example.org\n"
            )
            header = "id\ten\tuz\trelevant\trationale\n"
            for label in ["a,a", "b", ""]:
                (path / "intents.tsv").write_text(header + f"q\ten\tuz\t{label}\twhy\n")
                with self.assertRaises(ValueError):
                    load(path)
            (path / "intents.tsv").write_text(header + "q\ten\tuz\ta\twhy\n" * 2)
            with self.assertRaisesRegex(ValueError, "duplicate id"):
                load(path)

    def test_round_trip_and_stale_scores(self):
        data = load()
        scores = load_e5(SNAPSHOT, data)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "replay.tsv"
            save_e5(path, data, scores)
            self.assertEqual(scores, load_e5(path, data))
            text = path.read_text()
            for wrong in (
                text.replace(data.digest, "stale", 1),
                text.rsplit("\n", 2)[0],
            ):
                path.write_text(wrong)
                with self.assertRaises(ValueError):
                    load_e5(path, data)

    def test_full_report(self):
        data = load()
        summary, details = experiment(data, load_e5(SNAPSHOT, data))
        self.assertEqual(len(summary), 3 * len(DIRECTIONS))
        self.assertEqual(len(details), len(summary) * len(data.queries))
        for scores in summary.values():
            self.assertTrue(all(0 <= value <= 1 for value in scores.values()))
        self.assertIn("Paired differences", table(summary, details))
        ET.fromstring(chart(summary))
        self.assertEqual(paired_interval([0.25] * 3, draws=100), (0.25, 0.25))
