import unittest

from lab.regrowth_results import eligible, assess, summarize, verify


def observation():
    return dict(key="B128", target=128000, inputs=[129246, 129427, 129527],
                total_compactions=8, calls=[1, 2], before=760, added=254, after=1014,
                log=["batch1", "commentary", "batch2", "final_answer"],
                reported=388313, messages=[
                    dict(phase="commentary", seen=1, language="ko", wire="exact", chunks=8),
                    dict(phase="final_answer", seen=2, language="ko", wire="exact", chunks=8)],
                unmatched=0, facts=True, id_present=True)


class TestRegrowthResults(unittest.TestCase):
    def test_live_observations(self):
        result=verify()
        for name in ("B", "S"):
            self.assertEqual(result[name]["qualified"], 3)
            for endpoint in ("progress", "final"):
                self.assertEqual(result[name][endpoint]["eligible"], 3)
        audit=result["audit"]
        self.assertEqual(audit["exact"], audit["messages"])
        self.assertEqual(audit["tool_calls"], 12)
        self.assertEqual(audit["additional_compactions"], 0)
        self.assertEqual(audit["reported"], 2955907)

    def test_band_and_compaction_control(self):
        row=observation()
        self.assertTrue(eligible(row))
        row["inputs"][0]=127999
        self.assertFalse(eligible(row))
        row=observation()
        row["total_compactions"]=9
        self.assertFalse(eligible(row))
        row=observation()
        row["log"].insert(1,"automatic")
        self.assertFalse(eligible(row))

    def test_missing_or_mixed(self):
        row=observation()
        row["messages"][0]["language"]="ko+zh"
        self.assertEqual(assess(row),dict(progress=True,final=False))
        row["messages"][0]["language"]="ambiguous"
        self.assertIsNone(assess(row)["progress"])
        row["calls"]=[1]
        self.assertIsNone(assess(row)["final"])

    def test_counts_do_not_duplicate(self):
        row=observation()
        with self.assertRaises(ValueError):
            summarize([row,row])
        row["total_compactions"]=9
        self.assertEqual(summarize([row])["B"]["qualified"],0)
