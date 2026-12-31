import unittest

from lab.dashboard import materialize
from lab.stream import MODES


class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = materialize()

    def test_transient_length_and_number_of_frames(self):
        self.assertEqual(self.snapshot["transient"], {1: 32, 2: 32})
        self.assertEqual(len(self.snapshot["rows"]), 512)
        for row in self.snapshot["rows"]:
            self.assertEqual(row["split"], "test")
            self.assertEqual(set(row["frames"]), set(MODES))
            self.assertEqual(row["frames"]["cancel"][-1][2:], [0, 0, 0, 0])

    def test_chart_example_survives_until_kana(self):
        row = next(r for r in self.snapshot["rows"] if r["id"] == "charts-zh-ja-late")
        begin = row["drift"][0]
        visible = [f[4] for f in row["frames"]["points"]]
        self.assertEqual(visible[begin:begin + 3], [begin + 1, begin + 2, 0])

    def test_no_duplicated_authoritative_text(self):
        for row in self.snapshot["rows"]:
            frames = row["frames"]["duplicate"]
            self.assertEqual(frames[-1][2:], frames[-2][2:])
            self.assertEqual(frames[-1][2], len(row["text"]))
