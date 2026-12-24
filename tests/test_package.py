import csv
import hashlib
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from benchmark.bilingual import PASSAGES
from benchmark.data import load
from benchmark.exchange import QUERY_LANGS
from benchmark.package import package


class PackageTest(unittest.TestCase):
    def test_release_assets_cover_all_conditions_and_offline_scripts(self):
        data = load()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "bundle"
            package(root, "test")
            with ZipFile(root / "beir-pilot.zip") as beir:
                for query in QUERY_LANGS:
                    for view in PASSAGES:
                        name = f"{query}-to-{view}/"
                        self.assertEqual(
                            len(beir.read(name + "queries.jsonl").splitlines()),
                            len(data.queries),
                        )
                        self.assertEqual(
                            len(beir.read(name + "corpus.jsonl").splitlines()),
                            len(data.docs),
                        )
                        self.assertEqual(
                            len(beir.read(name + "qrels/test.tsv").splitlines()),
                            1 + sum(map(len, data.relevant.values())),
                        )
            with ZipFile(root / "explorer-offline.zip") as app:
                self.assertEqual(app.read("REVISION.txt"), b"test\n")
                for name in ("demo-data.js", "app.js", "search.js", "style.css"):
                    self.assertIn(name, app.namelist())
                    self.assertIn(name.encode(), app.read("index.html"))
            with (root / "scholarships.csv").open(
                encoding="utf-8-sig", newline=""
            ) as stream:
                rows = list(csv.DictReader(stream))
                self.assertEqual(
                    [row["uz"] for row in rows], [d["uz"] for d in data.docs.values()]
                )
            for line in (root / "SHA256SUMS.txt").read_text().splitlines():
                digest, name = line.split()
                self.assertEqual(
                    digest, hashlib.sha256((root / name).read_bytes()).hexdigest()
                )
