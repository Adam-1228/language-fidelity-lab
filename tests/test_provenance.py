"""No genuine session, account or transcript input is required."""
import unittest

from lab.provenance_scan import summarize
from lab.provenance import account_summary, local_summary, distribution, case_summary, validate, DATA


def event(kind, **payload):
    import json
    return json.dumps({"type": kind, "payload": payload}, separators=(",", ":")).encode()


def receipt(owner, rid, n):
    return event("token_usage_record", thread_id=owner, response_id=rid, turn_id="t",
                 root_turn_id="r", usage={"input_tokens": n-2, "cached_input_tokens": 3,
                                          "output_tokens": 2, "total_tokens": n})


class AggregationTests(unittest.TestCase):
    def test_indexed_owner_overrides_inherited_header(self):
        result = summarize([event("session_meta", id="parent", source="test"),
                            receipt("child", "rid", 12)], "child")
        result["indexed_kind"] = "auxiliary"
        totals = local_summary([result])
        self.assertEqual(totals["main_tokens"], 0)
        self.assertEqual(totals["auxiliary_tokens"], 12)
        self.assertEqual(totals["reclassified"], 1)

    def test_daily_and_duration_independent(self):
        sample = {"summary": {"lifetimeTokens": 72, "peakDailyTokens": 50,
                              "longestRunningTurnSec": 123},
                  "dailyUsageBuckets": [{"startDate":"2026-01-01","tokens":50},
                                        {"startDate":"2026-01-02","tokens":22}]}
        result = account_summary(sample)
        self.assertEqual((result["daily_peak"], result["max_turn_seconds"]), (50, 123))
        for k in ("lifetimeTokens", "peakDailyTokens"):
            with self.assertRaises(ValueError):
                account_summary({**sample, "summary": {**sample["summary"], k: 0}})
        sample["dailyUsageBuckets"][1]["startDate"] = "2026-01-01"
        with self.assertRaises(ValueError):
            account_summary(sample)

    def test_owned_receipts_only_and_no_cache_addition(self):
        result = summarize([event("session_meta", id="home", source="test"),
                            receipt("home", "a", 10), receipt("home", "a", 10),
                            receipt("home", "b", 12), receipt("other", "c", 90)], "home")
        data = local_summary([result])
        self.assertEqual(data["tokens"], 22)
        self.assertEqual(data["cached_input"], 6)
        self.assertEqual(data["duplicates"], 1)
        self.assertEqual(data["turn_tokens"]["max"], 22)
        self.assertEqual(data["root_tokens"]["max"], 22)

    def test_conflicting_duplicate_is_not_chosen_silently(self):
        result = summarize([event("session_meta", id="home", source="test"),
                            receipt("home", "a", 10), receipt("home", "a", 17)], "home")
        with self.assertRaises(ValueError):
            local_summary([result])

    def test_pairs_are_bound_to_their_own_turn_and_bin(self):
        row = dict(compactions=8, prior_input=128000, same_turn=True)
        data = case_summary([{"one": row}], ["one"])
        self.assertEqual(data["cross_table"][2][1], 1)
        with self.assertRaises(ValueError):
            case_summary([{"one": row}, {"one": row}], ["one"])
        with self.assertRaises(ValueError):
            case_summary([{"one": {**row, "same_turn": False}}], ["one"])

    def test_frozen_report_and_marginals(self):
        import json
        data = json.loads(DATA.read_bytes())
        validate(data)
        data["natural"]["cross_table"][0][0] += 1
        with self.assertRaises(ValueError):
            validate(data)

    def test_nearest_rank_no_interpolation(self):
        self.assertEqual(distribution([9, 2, 6, 4])["p50"], 4)
        self.assertEqual(distribution([]), {"n": 0})


class ProfileEvidenceTests(unittest.TestCase):
    def setUp(self):
        # Artificial values exercise the dimensional checks without publishing a profile.
        self.report = dict(account=dict(lifetime=300000000, daily_peak=100000000,
                                        max_turn_seconds=7200, peak_bucket="day_one"),
                           snapshot=dict(files=3), local=dict(receipts=7, turn_tokens=dict(n=2, max=55),
                                                             duration_ms=dict(n=2)))
        self.evidence = dict(display=dict(lifetime_100m=3, peak_100m=1, longest_days=0, longest_hours=2),
                             comparison=dict(peak_field="peakDailyTokens", duration_field="longestRunningTurnSec",
                                             earlier_peak=100000000, earlier_longest=7200,
                                             earlier_peak_bucket="day_one"),
                             single_task_peak_verified=False, continuous_compute_verified=False,
                             local_check=dict(files=3, owned=7, summed_max=55, with_counter=7,
                                              counter_turns=2, differing_counter=0, max_counter=55,
                                              numeric_pairs=2, max_elapsed=300, reaches_peak=0, reaches_longest=0))

    def test_visible_precision_is_not_exact_seconds(self):
        from lab.provenance import validate_profile
        validate_profile(self.report, self.evidence)
        self.evidence["display"]["longest_hours"] = 8
        with self.assertRaises(ValueError):
            validate_profile(self.report, self.evidence)

    def test_daily_measure_cannot_be_relabelled_per_turn(self):
        from lab.provenance import validate_profile
        self.evidence["comparison"]["peak_field"] = "perTurnTokens"
        with self.assertRaises(ValueError):
            validate_profile(self.report, self.evidence)

    def test_activity_cannot_be_inferred_from_elapsed_time(self):
        from lab.provenance import validate_profile
        self.evidence["continuous_compute_verified"] = True
        with self.assertRaises(ValueError):
            validate_profile(self.report, self.evidence)


class ScannerTests(unittest.TestCase):
    def test_snapshot_and_compaction_never_create_new_receipts(self):
        lines = [
            event("session_meta", id="home", source="test"),
            event("event_msg", type="task_started", turn_id="t"),
            event("event_msg", type="token_count", info={
                "last_token_usage": {"input_tokens": 120},
                "total_token_usage": {"total_tokens": 1000000000}}),
            event("compacted", latest_token_usage_record={"usage": {"total_tokens": 78}}),
            receipt("home", "same", 10),
            receipt("other", "foreign", 200),
        ]
        result = summarize(lines, "home")
        self.assertEqual(len(result["receipts"]), 1)
        self.assertEqual(result["stats"]["foreign"], 1)
        self.assertEqual(result["stats"]["compactions"], 1)

    def test_no_transcript_passes_through(self):
        import json
        lines = [event("session_meta", id="home", source="test", cwd="secret"),
                 event("response_item", role="assistant", type="message", phase="commentary",
                       content=[{"type":"output_text", "text":"secret"}])]
        self.assertNotIn("secret", json.dumps(summarize(lines, "home")))
