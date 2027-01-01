"""Offline tests for source identity, evidence dates and the shipped fixtures."""
import datetime
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "verify"))
from check_claims import run


def load(name):
    return json.loads((ROOT / "tests" / "fixtures" / name).read_text(encoding="utf8"))


class ClaimsTests(unittest.TestCase):
    def setUp(self):
        self.sources = load("sources.json")
        self.facts = load("facts-good.json")
        self.date = datetime.date(2026, 12, 20)

    def check(self):
        return run(self.sources, self.facts, self.date)

    def test_existing_examples(self):
        self.assertEqual(self.check(), ([], []))
        self.facts = load("facts-bad.json")
        self.assertEqual(len(self.check()[0]), 5)

    def test_same_origin(self):
        for url in ("https://example.org/1", "http://www.example.org/1/?utm_source=test#detail"):
            self.sources["S2"]["url"] = url
            self.assertTrue(self.check()[0])
        self.sources["S1"]["url"] = "https://youtube.com/watch?v=T01vMi-6Nhw"
        self.sources["S2"]["url"] = "https://youtu.be/T01vMi-6Nhw?t=40"
        self.assertTrue(self.check()[0])

    def test_invalid_source(self):
        for key, value in (("publisher", "  RECORDS  OFFICE "), ("publisher", ""),
                           ("url", ""), ("url", "no-url"), ("url", "https://["),
                           ("retrieved", "bad"), ("retrieved", None), ("retrieved", "2026-12-21")):
            with self.subTest(key=key, value=value):
                self.sources = load("sources.json")
                self.sources["S2"][key] = value
                self.assertTrue(self.check()[0])

    def test_unconfirmed_claim(self):
        self.facts["facts"][0]["status"] = "unverified"
        self.assertTrue(self.check()[0])

    def test_age_remains_advisory(self):
        self.sources["S1"]["retrieved"] = "2025-01-01"
        failures, warnings = self.check()
        self.assertFalse(failures)
        self.assertTrue(warnings)


if __name__ == "__main__":
    unittest.main()
