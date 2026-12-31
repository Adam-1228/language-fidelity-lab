"""Counterexamples only. Test data never enter the natural cohort."""
import json
import subprocess
import unittest
from pathlib import Path

from lab.phase4d import plan, assess, compare, quantile


class Phase4DTests(unittest.TestCase):
    def test_short_or_lost_source_is_not_invented(self):
        for raw in ("我", "我看过", "这是文字。"):
            self.assertEqual(plan(raw), [])
        self.assertEqual(plan("확인할게."), [])

    def test_mixed_spans_protect_hangul(self):
        raw = "지금 检查一下 파일을 볼게."
        self.assertEqual(plan(raw), [(3, 7)])
        good = assess(raw, ["확인한 뒤"], ["检查一下"])
        self.assertEqual(good["candidate"], "지금 확인한 뒤 파일을 볼게.")
        self.assertTrue(good["proxy"])

    def test_semantic_faults_rejected_even_with_perfect_roundtrip(self):
        raw = "已经完成了 3 项检查。"
        self.assertTrue(assess(raw, ["확인 3건을 완료했어."], [raw])["proxy"])
        for text in ("확인 4건을 완료했어.", "확인 3건을 완료하지 않았어.",
                     "확인 3건을 완료할 예정이야.", "", raw):
            self.assertFalse(assess(raw, [text], [raw])["proxy"])

    def test_backtranslation_is_evidence_only(self):
        self.assertEqual(compare("检查", "检查"), 1)
        self.assertEqual(compare("检查", "状态"), 0)
        self.assertFalse(assess("现在继续检查文件。", ["이제 파일을 계속 확인해."],
                                ["已经暂停。"])["proxy"])
        self.assertEqual(quantile([9, 2, 6, 4], 0.5), 4)

    def test_guard_and_controls(self):
        script = Path(__file__).resolve().parents[1] / "lab/phase4d_guard.mjs"
        payload = ["지금 확인해. 正在检查。", "확인 중이야.", "我"]
        resp = subprocess.run(["node", str(script)], input=json.dumps(payload).encode(),
                              capture_output=True, check=True)
        rows = json.loads(resp.stdout)
        self.assertTrue(rows[0]["safe"])
        self.assertTrue(rows[0]["prior_visible"])
        self.assertFalse(rows[0]["empty"])
        self.assertTrue(rows[1]["exact"])
        self.assertTrue(rows[2]["empty"])
        self.assertNotIn("지금", resp.stdout.decode())


if __name__ == "__main__":
    unittest.main()
