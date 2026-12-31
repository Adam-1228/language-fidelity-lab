import unittest
from collections import Counter
from itertools import groupby

from lab.pilot import design, task, check_messages


class DesignTests(unittest.TestCase):
    def test_balanced_blocks_and_no_prompt_leakage(self):
        rows = design()
        self.assertEqual(len(rows), len({r["id"] for r in rows}))
        self.assertEqual(len(rows), 36)
        self.assertEqual(sum(r["pair"] for r in rows), 12)
        self.assertEqual(Counter(r["target"] for r in rows), {"ja":18, "zh":18})
        for _, group in groupby(rows, key=lambda r: r["block"]):
            block = list(group)
            self.assertEqual(len(block), 3)
            self.assertEqual(len({task(r)[0] for r in block}), 1)
            self.assertEqual(len({task(r)[1][0] for r in block}), 3)
            self.assertEqual(sum(r["pair"] for r in block), 1)
            self.assertTrue(all(r["target"] != r["source"] for r in block))

    def test_phase_and_timing(self):
        self.assertEqual(check_messages([("commentary",0),("commentary",1),("final_answer",2)]),
                         {"post_tool_progress":1, "final":1, "unclassified":0})
        self.assertEqual(check_messages([(None,1),("final_answer",2)])["post_tool_progress"],0)
        self.assertEqual(check_messages([(None,1),("final_answer",2)])["unclassified"],1)
