import json
import unittest

from lab.report import DATA, REPORT, build


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(DATA.read_text(encoding="utf-8"))

    def test_public_report_is_current(self):
        self.assertEqual(build(self.data), REPORT.read_text(encoding="utf-8"))

    def test_inconsistent_counts_do_not_publish(self):
        self.data["preceding_input"]["unknown"]["messages"] += 1
        with self.assertRaises(ValueError):
            build(self.data)

    def test_impossible_count_with_matching_totals_is_rejected(self):
        self.data["preceding_input"]["unknown"]["ambiguous"] = 3
        self.data["preceding_input"]["lt_200k"]["ambiguous"] = 0
        self.data["preceding_input"]["ge_200k"]["ambiguous"] = 0
        with self.assertRaises(ValueError):
            build(self.data)
