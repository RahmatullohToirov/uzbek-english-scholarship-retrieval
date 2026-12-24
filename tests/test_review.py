"""Synthetic unit fixtures only. No reviewer responses are stored in the repository."""

import json
import tempfile
import unittest
from pathlib import Path

from benchmark.data import load
from benchmark.orthography import script_data
from benchmark.review import compare, make, packet


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.data = script_data(load())
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.first = Path(tmp.name) / "a.json"
        self.second = Path(tmp.name) / "b.json"
        self.sample = packet(self.data, ["q02"], 1)

    def test_blinding_and_stable_shuffling(self):
        other = packet(self.data, ["q02"], 2)
        self.assertCountEqual(self.sample, other)
        self.assertNotEqual(self.sample, other)
        self.assertEqual(packet(self.data, ["q02"], 1), self.sample)
        self.assertEqual(len(self.sample), len(self.data.docs))
        for row in self.sample:
            self.assertEqual(set(row), {"key", "question", "document"})
        make(self.data, ["q02"], 1, self.first)
        html = self.first.read_text()
        self.assertNotIn("/*PACKET*/", html)
        self.assertNotIn(self.data.queries["q02"]["rationale"], html)
        self.assertNotIn("https://", html)
        with self.assertRaises(FileExistsError):
            make(self.data, ["q02"], 1, self.first)
        with self.assertRaises(ValueError):
            packet(self.data, ["q02", "q02"], 1)

    def record(self, path, labels):
        path.write_text(
            json.dumps([[r["key"], v] for r, v in zip(self.sample, labels)])
        )

    def test_agreement_excludes_uncertain_and_handles_marginals(self):
        # With equal class marginals and one disagreement out of four in each
        # direction, observed agreement is 1/2 and chance agreement is 1/2.
        n = len(self.sample)
        self.record(self.first, "0011" + "?" * n)
        self.record(self.second, "0101" + "0" * n)
        report = compare(self.data, self.first, self.second)
        self.assertEqual(report["uncertain"], n - 4)
        self.assertEqual(report["cohen_kappa"], 0)
        self.assertEqual(report["agreement"], 0.5)
        self.record(self.second, "0011" + "?" * n)
        self.assertEqual(compare(self.data, self.first, self.second)["cohen_kappa"], 1)
        self.record(self.first, "0" * n)
        self.record(self.second, "0" * n)
        report = compare(self.data, self.first, self.second)
        self.assertIsNone(report["cohen_kappa"])
        self.assertEqual(report["adjudication_queue"][0]["program"], "clarendon")
        self.record(self.first, "?" * n)
        self.assertIsNone(compare(self.data, self.first, self.second)["agreement"])

    def test_invalid_or_incomplete_packets(self):
        n = len(self.sample)
        self.record(self.first, "0" * n)
        for labels in ("0", "x" * n, [""] * n):
            self.record(self.second, labels)
            with self.assertRaises(ValueError):
                compare(self.data, self.first, self.second)
        self.second.write_text(json.dumps([["unknown", "1"]]))
        with self.assertRaisesRegex(ValueError, "stale"):
            compare(self.data, self.first, self.second)
        self.record(self.first, "1")
        self.record(self.second, "1")
        with self.assertRaisesRegex(ValueError, "full corpus"):
            compare(self.data, self.first, self.second)
