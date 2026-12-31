import json
import unittest
from collections import Counter
from unicodedata import name

from lab.benchmark import RESULTS, run
from lab.corpus import read_cases


def without_protected(row):
    skipped = {i for a, b, _ in row["protected"] for i in range(a, b)}
    return "".join(c for i, c in enumerate(row["text"]) if i not in skipped)


def scripts(text):
    found = set()
    for c in text:
        label = name(c, "")
        for marker in ("HANGUL", "CJK UNIFIED", "LATIN", "HIRAGANA", "KATAKANA"):
            if marker in label:
                found.add(marker)
    return found


class ResultsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.public = json.loads(RESULTS.read_bytes())

    def test_independent_complete_item_check(self):
        permitted = dict(ko={"HANGUL"}, en={"LATIN"}, zh={"CJK UNIFIED"},
                         ja={"CJK UNIFIED", "HIRAGANA", "KATAKANA"})
        for split in ("dev", "test"):
            for policy in ("flat_hold", "scoped_hold"):
                counts = Counter()
                for row in read_cases():
                    if row["split"] != split:
                        continue
                    text = row["text"] if policy == "flat_hold" else without_protected(row)
                    passes = scripts(text) <= permitted[row["target"]]
                    if passes and row["drift"]:
                        counts["exposed"] += 1
                    if not passes and not row["drift"]:
                        counts["lost"] += 1
                for key in ("exposed", "lost"):
                    self.assertEqual(self.public[split]["primary"][policy][key], 9 * counts[key])

    def test_deterministic_full_run(self):
        self.assertEqual(self.public, run())

    def test_all_partitions_reconcile(self):
        for split in ("dev", "test"):
            group = self.public[split]
            for policy, totals in group["primary"].items():
                for axis in ("by_mode", "by_target", "by_kind"):
                    for metric in ("bad", "exposed", "valid", "lost", "protected", "transient"):
                        actual = sum(row[policy][metric] for row in group[axis].values())
                        self.assertEqual(actual, totals[metric])
                self.assertEqual(totals["valid"], totals["timed"] + totals["lost"])
                self.assertEqual(group["cancel"][policy]["stale_visible"], 0)
