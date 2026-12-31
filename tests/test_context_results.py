import unittest
from lab.context_results import evaluate, audit, event_counts, paired, verify, summarize


def fixture():
    return dict(calls=[1, 2], messages=[
        dict(phase="commentary", seen=1, language="ko", wire="exact", chunks=7),
        dict(phase="final_answer", seen=2, language="ko", wire="exact", chunks=8)],
        log=["batch1", "commentary", "batch2", "final_answer"], key="L8", prior=46,
        first=7968, reported=25000, id_present=True, facts=True, unmatched=0)


class ContextResults(unittest.TestCase):
    def test_actual_study(self):
        result = verify()
        self.assertEqual(result["total"]["requests"], 10)
        self.assertEqual(result["observed"]["progress"]["eligible"], 11)
        self.assertEqual(result["observed"]["final"]["eligible"], 10)
        self.assertEqual(result["interrupted"]["final"]["unevaluable"], 1)
        self.assertEqual(result["observed"]["automatic"], 4)
        self.assertEqual(result["observed"]["manual"], 22)
        self.assertEqual(result["observed"]["exact"], result["observed"]["messages"])
        self.assertEqual(result["observed"]["reported"], 1878955)
        self.assertEqual(result["reminder"]["progress"], "both_correct")

    def test_duplicate_interruption(self):
        with self.assertRaises(ValueError):
            summarize(dict(rows=[fixture()], interrupted=[fixture()],
                           parent_manual=0, paired_parent=False))

    def test_wrong_final(self):
        row=fixture()
        row["messages"][1]["language"]="ko+zh"
        self.assertEqual(evaluate(row),{"progress":False,"final":True})
        row["messages"][0]["language"]="ambiguous"
        self.assertIsNone(evaluate(row)["progress"])
        row["calls"]=[2,1]
        self.assertIsNone(evaluate(row)["final"])

    def test_event_position(self):
        self.assertEqual(event_counts(["manual","batch1","automatic","commentary","batch2","automatic"]),
                         (1,2,[1,2]))
        self.assertEqual(event_counts(["automatic","batch1"]),(0,1,[0]))

    def test_missing_is_not_clean(self):
        row=fixture()
        row["messages"].pop(0)
        counts=audit([row])
        self.assertEqual(counts["progress"]["eligible"],0)
        self.assertEqual(counts["final"]["eligible"],1)
        self.assertIsNone(paired([row],False))

    def test_fork_guard(self):
        before,after=fixture(),fixture()
        before["key"]="F0"
        after["key"]="F1"
        before["messages"][0]["language"]="zh"
        self.assertIsNone(paired([before,after],False))
        self.assertEqual(paired([before,after],True)["progress"],"recovered")
        self.assertEqual(paired([before,after],True)["final"],"both_correct")
