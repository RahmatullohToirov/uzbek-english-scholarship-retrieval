import tempfile
import unittest
from pathlib import Path

from benchmark.data import DATA, load, source_catalog
from benchmark.growth import matched_sets


class SourceTests(unittest.TestCase):
    def test_catalog_and_pilot_membership(self):
        data = load()
        sources = source_catalog(data)
        self.assertEqual(set(data.docs), set(sources))
        self.assertEqual(len(data.docs), 72)
        self.assertEqual(len(data.queries), 96)
        self.assertEqual(sum(map(len, data.relevant.values())), 126)
        small, large = matched_sets(data, sources)
        self.assertEqual(len(small.docs), 24)
        self.assertEqual(len(small.queries), 30)
        self.assertEqual(small.relevant, large.relevant)
        self.assertTrue(set.union(*small.relevant.values()) <= small.docs.keys())
        self.assertEqual(
            set(f"q{i:02d}" for i in range(1, 33)) - large.queries.keys(),
            {"q25", "q28"},
        )

    def test_disallow_incomplete_metadata_and_repeated_urls(self):
        data = load()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sources.tsv"
            content = (DATA / "sources.tsv").read_text()
            path.write_text(content.replace("chevening", "obsolete"))
            with self.assertRaisesRegex(ValueError, "IDs must match"):
                source_catalog(data, path)
            path.write_text(content.replace("2026-12-24", "invalid", 1))
            with self.assertRaises(ValueError):
                source_catalog(data, path)
        data.docs["wiut"]["source"] = data.docs["newuu"]["source"] + "#different"
        with self.assertRaisesRegex(ValueError, "duplicate"):
            source_catalog(data)

    def test_new_positives_in_two_original_questions(self):
        data = load()
        self.assertEqual(
            data.relevant["q25"], {"clarendon", "rhodes", "pershing", "weidenfeld"}
        )
        self.assertEqual(data.relevant["q28"], {"erasmus", "gates", "kaust"})
        self.assertEqual(data.relevant["q81"], {"wiut", "newuu"})
