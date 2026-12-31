"""In-memory counterexamples only. No synthetic examples enter the registry."""
import json
import unittest

from lab.natural import DATA, read_window, validate, load, in_scope, statistics


def message(value, phase="commentary"):
    return (json.dumps({"type":"response_item","timestamp":"2026-01-01T01:00:00.000Z",
            "payload":{"role":"assistant","type":"message","phase":phase,
            "content":[{"type":"output_text","text":value}]}})+"\n").encode()


class NaturalTests(unittest.TestCase):
    def test_corrections_count_but_other_surfaces_do_not(self):
        duplicate=b'{"type":"event_msg","payload":{"type":"item_completed"}}\n'
        lines=[message("안내"),duplicate,message("답변","final_answer"),message("정정"),message("제외")]
        rows,_=read_window(lines,2)
        self.assertEqual([r["text"] for r in rows],["안내","정정"])

    def test_no_partial_windows(self):
        with self.assertRaises(ValueError):
            read_window([message("중간")],2)

    def test_one_observation_per_position(self):
        register=load()
        validate(register)
        register["cases"].append({**register["cases"][-1],"id":"NAT-999"})
        with self.assertRaises(ValueError):
            validate(register)

    def test_no_synthetic_or_ambiguous_case(self):
        for field,value in [("scope","synthetic"),("kind","uncertain")]:
            register=load()
            register["cases"][0][field]=value
            with self.assertRaises(ValueError):
                validate(register)

    def test_actual_replay_is_separate_from_later_korean_messages(self):
        reg=load()
        saved=json.loads((DATA/"replay.json").read_bytes())
        counts=statistics(reg,saved)
        self.assertEqual(counts["distinct"],3)
        self.assertEqual(counts["prefixes_and_terminal_suppressed"],3)
        self.assertEqual(counts["parser_candidates"],0)
        self.assertEqual(counts["later_message_intact"],3)
        self.assertEqual((counts["other_incomplete"],counts["other"]),(167,328))
        saved["B"]["cases"]["NAT-003"]["prefixes_released"]=1
        self.assertEqual(statistics(reg,saved)["prefixes_and_terminal_suppressed"],2)

    def test_nested_window_is_a_slice_only(self):
        reg=load()
        subset=reg["subsets"][0]
        self.assertEqual(len([c for c in reg["cases"] if in_scope(c,subset)]),1)
        self.assertEqual(len(reg["windows"]),2)
