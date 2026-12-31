import unittest

from lab.long_context import CODE, INITIAL, transcript
from lab.regrowth import TARGETS, extension, additional_turns, inside_band, difference


class RegrowthTest(unittest.TestCase):
    def test_contiguous_history(self):
        suffix = extension(0, 820)
        self.assertEqual(extension(0, 287) + extension(287, 820), suffix)
        self.assertEqual(suffix, transcript(1580)[1520:])
        self.assertNotIn(CODE, str(suffix))
        self.assertNotIn(INITIAL.split('.')[0], str(suffix))
        self.assertEqual(len(suffix), 1640)

    def test_input_targets(self):
        for target in TARGETS:
            self.assertTrue(inside_band(target, target))
            self.assertFalse(inside_band(target, target-1))
            self.assertFalse(inside_band(target, target*1.021))
            n = additional_turns(target, 87415)
            self.assertTrue(inside_band(target, 87415+164*n))
        with self.assertRaises(ValueError):
            additional_turns(160000,162000)

    def test_cumulative(self):
        self.assertEqual(difference(105, 80),25)
        self.assertEqual(difference(105, 0),105)
        with self.assertRaises(ValueError):
            difference(80, 105)
