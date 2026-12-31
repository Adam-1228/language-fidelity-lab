import unittest
from selective.check import check,load,terms,semantic,clock,score_language


class Integrity(unittest.TestCase):
    def test_data(self):
        report=check()
        self.assertEqual(report["browser"]["n"],108)
        self.assertTrue(report["meaning"]["reliable"])

    def test_bad_numbers_and_changed_direction(self):
        self.assertNotEqual(terms("6개 a.txt"),terms("8개 a.txt"))
        self.assertNotEqual(terms("a.txt 파일"),terms("A.txt 파일"))
        self.assertEqual(terms("a 에서 b"),terms("b 에서 a"))  # requires the direct reviewer

    def test_fail_closed_on_status_mismatch(self):
        trials=load("frames")
        trials[0]["state"]="unexpected"
        with self.assertRaises(ValueError):
            clock(trials)

    def test_reject_extra_claim_in_archived_message(self):
        trials=load("frames")
        trials[0]["text"]+=" 모든 후속 작업도 완료됐어."
        with self.assertRaises(ValueError):
            clock(trials)

    def test_counterfactual_correctness(self):
        trials=load("language")
        trials.pop()
        with self.assertRaises(ValueError):
            score_language(trials)

    def test_missing_grade(self):
        evaluations=load("review")
        evaluations["judgments"].pop()
        with self.assertRaises(ValueError):
            semantic(evaluations)
