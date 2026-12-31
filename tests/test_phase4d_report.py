import json
import unittest

from lab.phase4d import DATA
from lab.phase4d_report import verify


class ReplayIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.observed = json.loads((DATA/"observations.json").read_bytes())

    def test_posthoc_reverse_check_is_synthetic_only(self):
        from lab.phase4d_diagnostic import prior_pairs
        from lab.phase4d import compare
        examples = {i:src for i,src,_ in prior_pairs()}
        saved = json.loads((DATA/"synthetic-check.json").read_bytes())
        self.assertTrue(saved["post_hoc"] and saved["synthetic_only"])
        self.assertEqual(sorted(examples), sorted(v["id"] for v in saved["pairs"]))
        for item in saved["pairs"]:
            score = compare(examples[item["id"]], item["reverse"])
            self.assertEqual(round(score, 5), item["score"])
            self.assertEqual(score >= .45, item["passes"])
        self.assertEqual(sum(item["passes"] for item in saved["pairs"]), 1)

    def test_real_summary(self):
        info = verify(self.observed)
        self.assertEqual(sum(v["cases"] for v in info.values()), 16)

    def test_unapproved_or_text_field_rejected(self):
        self.observed["rows"][0]["candidate"] = "private"
        with self.assertRaises(ValueError):
            verify(self.observed)

    def test_duplicate_rejected(self):
        self.observed["rows"][0]["id"] = self.observed["rows"][1]["id"]
        with self.assertRaises(ValueError):
            verify(self.observed)

    def test_zero_latency_recovery_not_inferred(self):
        self.observed["summary"]["repair"]["under_100ms"] += 1
        with self.assertRaises(ValueError):
            verify(self.observed)

    def test_meaning_gate_cannot_be_skipped(self):
        repair = next(r["repair"] for r in self.observed["rows"] if r["repair"])
        repair["cues_ok"] = False
        repair["proxy"] = True
        with self.assertRaises(ValueError):
            verify(self.observed)
