import unittest

from lab.replay import CASES, render, replay, schedules


class ReplayTests(unittest.TestCase):
    def test_counts_and_lost_updates(self):
        self.assertEqual(replay(), dict(
            schedules=60, invalid=25, valid=35, immediate_exposures=21,
            held_exposures=0, final_screen_misses=21, valid_lost=0,
        ))

    def test_each_split_preserves_code_points(self):
        for text in ("안🚀녕", "e\u0301녕", "文"):
            for kind, pieces in schedules(text):
                if kind not in {"resume", "complete"}:
                    self.assertEqual("".join(pieces), text)

    def test_only_checked_text_appears_even_on_restore(self):
        for text, valid in CASES:
            for kind, pieces in schedules(text):
                with self.subTest(kind=kind, text=text):
                    frames = render(text, pieces, held=True)
                    if valid:
                        self.assertEqual(frames[-1], text)
                    else:
                        self.assertFalse(any("正" in frame for frame in frames))

    def test_good_prefix_can_be_followed_by_bad_suffix(self):
        message = "확인 중입니다. 正在检查。"
        pieces = ["확인 중입니다.", " 正", "在检查。"]
        self.assertIn("正", render(message, pieces, held=False)[1])
        self.assertNotIn("正", render(message, pieces, held=True)[1])
