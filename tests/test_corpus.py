import unittest
from collections import Counter
from itertools import permutations

from lab.corpus import LANGS, build, dump, read_cases


class CorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(build())

    def test_crossed_balanced_design(self):
        rows = self.rows
        self.assertEqual(len(rows), 1024)
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        counts = Counter((r["target"], r["other"], r["split"], bool(r["drift"])) for r in rows)
        for target, other in permutations(LANGS, 2):
            for split in ("dev", "test"):
                for invalid in (True, False):
                    self.assertEqual(counts[target, other, split, invalid], 20)
        self.assertEqual(Counter(r["target"] for r in rows), dict.fromkeys(LANGS, 256))

    def test_families_and_scored_text_do_not_cross_splits(self):
        for key in ("topic", "text"):
            sets = [{r[key] for r in self.rows if r["split"] == block} for block in ("dev", "test")]
            self.assertFalse(sets[0] & sets[1])

    def test_ranges_are_disjoint_and_nonempty(self):
        roles = set()
        for r in self.rows:
            last = 0
            for a, b, role in r["protected"]:
                self.assertTrue(last <= a < b <= len(r["text"]))
                roles.add(role)
                last = b
            if r["drift"]:
                start, stop = r["drift"]
                self.assertTrue(0 <= start < stop <= len(r["text"]))
                for a, b, _ in r["protected"]:
                    self.assertTrue(b <= start or a >= stop)
        self.assertEqual(roles, {"filename", "code", "quotation", "deliverable", "tool_literal"})

    def test_surface_twins_and_role_conflict(self):
        buckets = {(r["target"], r["other"], r["topic"], r["kind"]): r for r in self.rows}
        for (target, other, topic, kind), r in buckets.items():
            if kind in ("full", "disguised"):
                twin = "translation" if kind == "full" else "tool_literal"
                accepted = buckets[target, other, topic, twin]
                self.assertEqual(r["text"], accepted["text"])
                self.assertTrue(r["drift"])
                self.assertFalse(accepted["drift"])

    def test_exactly_rebuilds_committed_data(self):
        self.assertEqual(dump(self.rows), dump(read_cases()))
