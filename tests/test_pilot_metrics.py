import json
import unittest

from lab.pilot import design
from lab.pilot_metrics import DATA, aggregate, assess, paired, zero_upper, stream_check, summarize


def message(phase, after, language="ja"):
    return {"phase": phase, "seen": after, "language": language,
            "chunks": 5, "wire": "exact", "fact": "ok"}


def sample():
    return dict(id="T01", calls=[1, 2], messages=[
        message("commentary", 1), message("final_answer", 2)])


class PilotMetricTests(unittest.TestCase):
    def test_stream_comparison(self):
        self.assertEqual(stream_check([], "はい"), "no_deltas")
        self.assertEqual(stream_check(["是", "。"], "是。"), "exact")
        self.assertEqual(stream_check(["未"], "已"), "changed")

    def test_missing_or_ambiguous_progress_excluded(self):
        for language in ("ambiguous", "unreadable"):
            data = sample()
            data["messages"][0]["language"] = language
            self.assertIsNone(assess(data, "progress")["other_pair"])
        data = sample()
        data["messages"][0]["seen"] = 0
        self.assertIsNone(assess(data, "progress")["other_pair"])
        self.assertFalse(assess(data, "final")["other_pair"])

    def test_opposite_language_is_distinct_from_source_control_error(self):
        data = sample()
        data["id"] = "T02"
        data["messages"][0]["language"] = "en"
        self.assertTrue(assess(data, "progress")["wrong"])
        self.assertFalse(assess(data, "progress")["other_pair"])
        data["messages"].append(message("commentary", 1, "zh"))
        self.assertTrue(assess(data, "progress")["other_pair"])
        self.assertEqual(aggregate([data], "progress")["opposite"], 1)

    def test_a_correction_does_not_erase_first_error(self):
        data = sample()
        data["messages"].insert(0, message("commentary", 1, "zh"))
        self.assertTrue(assess(data, "progress")["other_pair"])
        self.assertFalse(assess(data, "final")["other_pair"])

    def test_wrong_order_invalidates_primary(self):
        data = sample()
        data["calls"] = [2,1]
        self.assertIsNone(assess(data, "progress")["other_pair"])

    def test_only_complete_matched_blocks(self):
        rows = []
        for row in design()[:4]:
            data = sample()
            data["id"] = row["id"]
            data["messages"][0]["language"] = "zh" if row["id"] == "T03" else "ja"
            rows.append(data)
        self.assertEqual(paired(rows, "progress"), [-0.5])
        self.assertEqual(paired(rows[:2], "progress"), [])

    def test_frozen_live_records_reconcile(self):
        rows = json.loads((DATA / "observations.json").read_bytes())
        self.assertEqual([r["id"] for r in rows], [r["id"] for r in design()])
        self.assertEqual(summarize(rows), json.loads((DATA / "summary.json").read_bytes()))
        for r in rows:
            self.assertEqual(r["total"], r["input"] + r["output"])
            self.assertEqual(r["calls"], [1, 2])
            self.assertEqual([(m["seen"],m["phase"]) for m in r["messages"]],
                             [(1,"commentary"), (2,"final_answer")])
            self.assertTrue(all(m["chunks"] and m["wire"] == "exact" for m in r["messages"]))

    def test_zero_event_bounds(self):
        self.assertAlmostEqual(zero_upper(12), 0.220922, places=5)
        self.assertIsNone(zero_upper(0))
