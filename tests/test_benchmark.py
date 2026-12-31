import unittest

from lab.benchmark import compare, evaluate, summarize
from lab.corpus import read_cases


class BenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = [r for r in read_cases() if r["split"] == "dev"]

    def test_paired_arms_and_specific_denominators(self):
        results = evaluate(self.data)
        eager = results["primary"]["eager"]
        self.assertEqual(eager["bad"], 2160)
        self.assertEqual(eager["exposed"], 2160)
        self.assertEqual(eager["valid"], 2448)
        self.assertEqual(eager["lost"], 0)
        self.assertEqual(eager["protected"], 2160)
        self.assertEqual(eager["bad_items"], 240)
        self.assertEqual(eager["items"], 512)
        self.assertEqual(eager["ticks_p95"], 0)
        self.assertEqual(results["cancel"]["eager"]["offered"], results["cancel"]["eager"]["exposed"])
        self.assertLess(results["cancel"]["eager"]["offered"], 240)

    def test_aggregate_never_counts_expected_cancellation_as_loss(self):
        cancelled = [s for s in compare(self.data[:4]) if s.mode == "cancel"]
        with self.assertRaises(ValueError):
            summarize(cancelled, "eager")

    def test_no_success_credit_for_blank_renderer(self):
        row = next(r for r in self.data if r["id"] == "builds-ko-technical")
        result = summarize([s for s in compare([row]) if s.mode != "cancel"], "scoped_hold")
        self.assertEqual(result["lost"], 9)
        self.assertEqual(result["timed"], 0)
        self.assertIsNone(result["ticks_p95"])
