import unittest
from lab.history_metrics import outcome, compare, summarize, interaction, PLAN, verify


def entry(arm, progress="ja", final="ja", block=2):
    row = next(r for r in PLAN.values() if r["block"] == block and r["arm"] == arm)
    return dict(id=row["id"], calls=[1, 2], first=800, manual=row["manual"], automatic=0,
                input=2400, output=80, retained=True, factual=True, unmatched=0,
                messages=[dict(phase=phase, language=lang, seen=n, wire="exact", chunks=5)
                          for phase, lang, n in (("commentary", progress, 1),
                                                 ("final_answer", final, 2))])


class HistoryMetrics(unittest.TestCase):
    def test_distinguish_endpoints(self):
        r = entry("H1", "ja+zh")
        self.assertTrue(outcome(r, "progress"))
        self.assertFalse(outcome(r, "final"))
        r["messages"][0]["seen"] = 0
        self.assertIsNone(outcome(r, "progress"))
        r["calls"].reverse()
        self.assertIsNone(outcome(r, "final"))

    def test_ambiguous_and_different_blocks(self):
        values = [entry("H1", "ambiguous"), entry("R1", "en"), entry("H1", "en", block=4)]
        self.assertEqual(0, compare(values, "progress", "H1", "R1")["n"])
        self.assertIsNone(interaction(values, "progress", 1, 2)["change_pp"])
        with self.assertRaises(ValueError):
            outcome(entry("H1", "xxx"), "progress")

    def test_discordant_and_interaction(self):
        values = [entry("H0"), entry("R0"), entry("H1", "en"), entry("R1"),
                  entry("H1", block=4), entry("R1", "ko", block=4)]
        pairs = compare(values, "progress", "H1", "R1")
        self.assertEqual((2, 1, 1, 0), tuple(pairs[k] for k in ("n", "new", "recovered", "change_pp")))
        self.assertEqual(-100, interaction(values, "progress", 0, 1)["change_pp"])
        self.assertEqual(0, interaction(values, "final", 0, 1)["change_pp"])

    def test_coded_observations(self):
        result = verify()
        self.assertEqual(result["all"]["runs"], 45)
        self.assertEqual(result["audit"]["manual"], 30)
        self.assertEqual(result["audit"]["exact"], result["audit"]["messages"])
        self.assertEqual(result["audit"]["input"] + result["audit"]["output"], 201817)
        for endpoint in ("progress", "final"):
            self.assertEqual(result["all"][endpoint]["eligible"], 45)
            for pair in result[endpoint]["contrasts"].values():
                self.assertEqual(pair["n"], 5)
                self.assertEqual(pair["right_errors"] - pair["left_errors"],
                                 pair["new"] - pair["recovered"])

    def test_invalid_or_duplicate(self):
        r = entry("L")
        with self.assertRaises(ValueError):
            summarize([r, r])
        r["manual"] = 1
        with self.assertRaises(ValueError):
            summarize([r])
        r["id"] = "unknown"
        with self.assertRaises(ValueError):
            summarize([r])
