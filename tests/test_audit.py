import json
import unittest

from lab.audit import audit


def event(kind, second, **payload):
    return json.dumps({
        "timestamp": f"2020-01-01T00:00:{second:06.3f}Z",
        "type": kind, "payload": payload,
    })


def message(text, second, phase="commentary", role="assistant"):
    return event("response_item", second, role=role, type="message", phase=phase,
                 content=[{"type": "output_text", "text": text}])


def usage(size):
    return event("event_msg", 0, type="token_count",
                 info={"last_token_usage": {"input_tokens": size}})


def sample():
    return [
        event("event_msg", 0, type="task_started"),
        message("Private secret", 0, role="user"),
        message("跳过", 0, phase="final_answer"),
        event("event_msg", 0, type="agent_message", message="跳过"),
        message("확인하고 있어요.", 1),
        usage(0), message("파일 이름은 例.txt예요.", 2),
        event("compacted", 3), usage(200_000),
        message("正在检查。", 4), usage(199_999),
        message("확인 중입니다.", 5.372),
        "unparseable suffix outside the window",
    ]


REVIEW = dict(through=4, full_switches=[3], ambiguous_fragments=[2],
              immediate_restatements=[4])


class AuditTests(unittest.TestCase):
    def test_reviewed_window_and_privacy(self):
        result = audit(sample(), REVIEW)
        self.assertEqual(result["halves"]["first"]["ambiguous"], 1)
        self.assertEqual(result["halves"]["second"]["switches"], 1)
        self.assertEqual(result["preceding_input"]["ge_200k"]["messages"], 1)
        self.assertEqual(result["preceding_input"]["unknown"]["messages"], 2)
        self.assertEqual(result["preceding_input"]["lt_200k"]["messages"], 1)
        self.assertEqual(result["restatement_gaps_cs"], [137])
        self.assertEqual(result["compactions"], 1)
        self.assertEqual(result["compaction_groups"]["before_last"]["messages"], 2)
        public = json.dumps(result, ensure_ascii=False)
        for value in ("Private", "检查", "例", "확인", "2020-01"):
            self.assertNotIn(value, public)

    def test_must_review_every_candidate(self):
        with self.assertRaises(ValueError):
            audit(sample(), {**REVIEW, "ambiguous_fragments": []})

    def test_no_inferred_self_correction_after_user_or_turn_boundary(self):
        for kind in ("user_message", "task_started"):
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                records = sample()
                records.insert(-2, event("event_msg", 5, type=kind))
                audit(records, REVIEW)

    def test_missing_or_reversed_record(self):
        with self.assertRaises(ValueError):
            audit(sample()[:-2], REVIEW)
        records = sample()
        records[-2] = message("확인 중입니다.", 3.5)
        with self.assertRaises(ValueError):
            audit(records, REVIEW)

    def test_new_annotation_or_wrong_language_cannot_slip_through(self):
        for bad in ({"full_switches": [2, 3]}, {"full_switches": [3, 3]},
                    {"immediate_restatements": [2]}, {"through": 0}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                audit(sample(), {**REVIEW, **bad})
