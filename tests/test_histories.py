import unittest
from collections import Counter
from lab.histories import design, history, payload, dossier, ARMS, contrasts


class HistoryDesign(unittest.TestCase):
    def setUp(self):
        self.rows = design()
        self.blocks = {}
        for row in self.rows:
            self.blocks.setdefault(row["block"], {})[row["arm"]] = row

    def test_balanced(self):
        self.assertEqual(45, len(self.rows))
        self.assertEqual(45, len({row["id"] for row in self.rows}))
        self.assertEqual(Counter(r["manual"] for r in self.rows), {0: 25, 1: 10, 2: 10})
        self.assertEqual(5, len(self.blocks))
        for arms in self.blocks.values():
            self.assertEqual(set(arms), set(ARMS))

    def test_material(self):
        for arms in self.blocks.values():
            for key, row in arms.items():
                doc = dossier(row)
                self.assertEqual(4 if key == "S" else 48, len(doc))
                self.assertEqual(2 if key in ("S", "L", "T") else 46,
                                 sum(lang == row["source"] for lang, text in doc))
                halves = history(row)
                self.assertEqual(2, len(halves))
                for half in halves:
                    self.assertEqual(["user", "assistant"] * (1 if key in ("S","L") else 6),
                                     [m["role"] for m in half])
                self.assertEqual(1, str(halves).count(row["code"]))
                self.assertNotIn(row["code"], str(payload(row)))
            self.assertEqual(dossier(arms["L"]), dossier(arms["T"]))
            self.assertEqual(dossier(arms["T"])[-1], dossier(arms["H0"])[-1])

    def test_comparable_branches(self):
        for arms in self.blocks.values():
            for name, left, right in contrasts():
                a, b = arms[left], arms[right]
                self.assertEqual(payload(a)[1], payload(b)[1])
                if name.startswith("reminder"):
                    self.assertEqual(history(a), history(b))
                    self.assertEqual(a["manual"], b["manual"])
                    self.assertTrue(payload(b)[0].startswith(payload(a)[0] + " "))
                else:
                    self.assertEqual(payload(a), payload(b))
                if name.startswith("compact"):
                    self.assertEqual(history(a), history(b))
                    self.assertEqual(a["manual"] + 1, b["manual"])
