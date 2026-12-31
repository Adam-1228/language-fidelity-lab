import unittest

from lab.corpus import read_cases
from lab.stream import MODES, POLICIES, Client, Event, permits, schedule, observe


class StreamingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.samples = {r["id"]: r for r in read_cases() if r["split"] == "dev"}

    def test_script_ambiguity_is_retained(self):
        self.assertTrue(permits("ja", "正在读取。"))
        self.assertFalse(permits("zh", "確認しています。"))
        self.assertTrue(permits("zh", "確認"))
        self.assertFalse(permits("ko", "API"))

    def test_same_input_different_roles(self):
        accepted = self.samples["builds-ko-zh-tool_literal"]
        rejected = self.samples["builds-ko-zh-disguised"]
        self.assertEqual(accepted["text"], rejected["text"])
        self.assertTrue(observe(accepted, "points", "flat_hold").lost)
        self.assertFalse(observe(accepted, "points", "scoped_hold").lost)
        self.assertFalse(observe(rejected, "points", "scoped_hold").exposed)
        self.assertTrue(observe(rejected, "points", "eager").exposed)

    def test_leak_before_kana_then_disappears(self):
        row = self.samples["builds-zh-ja-late"]
        result = observe(row, "points", "scoped_prefix")
        self.assertTrue(result.exposed)
        self.assertFalse(result.final_bad)
        self.assertFalse(observe(row, "points", "scoped_hold").exposed)

    def test_multibyte_boundaries_and_authoritative_snapshots(self):
        text = "🗂️한文かなÁ"
        for mode in MODES:
            with self.subTest(mode=mode):
                c = Client("ko", "eager", [])
                frames = [c.accept(e) for e in schedule(text, "ko", mode)]
                self.assertTrue(all(text.startswith(frame) for frame in frames))
                self.assertEqual(frames[-1], "" if mode == "cancel" else text)

    def test_cancellation_rejects_stale_completion(self):
        for p in POLICIES:
            c = Client("ko", p, [])
            c.accept(Event(1, "delta", "진행"))
            c.accept(Event(2, "cancel"))
            self.assertEqual(c.accept(Event(3, "complete", "완료")), "")

    def test_reconnect_and_completion_are_checked_again(self):
        for p in ("flat_hold", "scoped_prefix", "scoped_hold"):
            for mode in ("resume", "completion", "reconnect", "duplicate"):
                result = observe(self.samples["builds-ko-zh-full"], mode, p)
                self.assertFalse(result.exposed, (p, mode))

    def test_locale_change_takes_effect_before_payload(self):
        for p in POLICIES:
            self.assertFalse(observe(self.samples["builds-ko-native"], "locale", p).lost)

    def test_complete_can_replace_stream(self):
        c = Client("en", "scoped_prefix", [])
        self.assertEqual(c.accept(Event(10, "delta", "OK")), "OK")
        self.assertEqual(c.accept(Event(11, "complete", "完成")), "")

    def test_interleaving_isolated_items(self):
        left = Client("en", "scoped_prefix", [])
        right = Client("ko", "scoped_prefix", [])
        left.accept(Event(10, "delta", "Wait"))
        right.accept(Event(11, "delta", "기다려"))
        self.assertEqual(left.accept(Event(20, "delta", "ing")), "Waiting")
        self.assertEqual(right.accept(Event(21, "delta", "요")), "기다려요")
