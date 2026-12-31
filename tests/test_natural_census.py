"""Cohort and evidence boundaries. No private messages are test inputs."""
from collections import Counter
import unittest

from lab import natural


class NaturalCensusTests(unittest.TestCase):
    def test_all_natural_cases_but_separate_evidence(self):
        reg = natural.load()
        self.assertEqual(len(reg["cases"]), 19)
        info = natural.cohort_statistics(reg)
        self.assertEqual((info["screen_verified"], info["log_only"]), (3, 16))
        self.assertEqual(info["by_kind"], {
            "full_zh": 10, "mixed_han": 4, "short_han": 3, "single_han": 2,
        })
        self.assertEqual(info["reviewed"], 236)
        self.assertEqual(Counter(c["scope"] for c in reg["cases"]), {"natural": 19})

    def test_new_cases_cannot_claim_screen_evidence_or_include_private_text(self):
        for k, v in (("seen", True), ("seen", False), ("text", "placeholder"),
                     ("scope", "synthetic"), ("evidence", "screenshot_and_log"),
                     ("kind", "unconfirmed"), ("id", "NAT-001"), ("followup", None)):
            with self.subTest(k=k, v=v), self.assertRaises(ValueError):
                reg = natural.load()
                reg["cases"][-1][k] = v
                natural.validate(reg)

    def test_repeated_prior_case_and_inconsistent_totals_fail(self):
        for k, v in (("prior_ids", ["NAT-001"] * 3), ("new_cases", 19),
                     ("progress_reviewed", 2), ("eligible_main_records", 34845),
                     ("index_matched_pairs", 15), ("reviewed", 235)):
            with self.subTest(k=k), self.assertRaises(ValueError):
                reg = natural.load()
                reg["census"][k] = v
                natural.validate(reg)
