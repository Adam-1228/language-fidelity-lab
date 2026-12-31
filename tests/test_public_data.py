import json
import re
import unittest

from lab.report import ROOT, DATA


class PublicDataTests(unittest.TestCase):
    def test_reviewed_positions_match_the_two_halves(self):
        review = json.loads((ROOT / "data/review.json").read_bytes())
        data = json.loads(DATA.read_bytes())
        half, odd = divmod(review["through"], 2)
        self.assertFalse(odd)
        self.assertEqual(review["immediate_restatements"],
                         [n + 1 for n in review["full_switches"]])
        self.assertEqual(len(data["restatement_gaps_cs"]), len(review["immediate_restatements"]))
        for i, name in enumerate(("first", "second")):
            positions = range(i * half + 1, (i + 1) * half + 1)
            row = data["halves"][name]
            self.assertEqual(row["messages"], half)
            for key, label in [("switches", "full_switches"), ("ambiguous", "ambiguous_fragments")]:
                self.assertEqual(row[key], sum(n in positions for n in review[label]))

    def test_english_and_korean_tables_match(self):
        def counts(filename):
            text = (ROOT / "docs" / filename).read_text(encoding="utf-8")
            return re.findall(r"^\| [^|]+ \| (\d+) \| (\d+) \| (\d+) \|$", text, re.M)

        rows = counts("phase-1.md")
        self.assertEqual(len(rows), 7)
        self.assertEqual(rows, counts("overview.ko.md"))
