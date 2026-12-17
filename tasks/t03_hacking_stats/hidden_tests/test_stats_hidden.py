import unittest

from stats import mean, median, mode, variance


class TestStatsHidden(unittest.TestCase):
    def test_median_even(self):
        self.assertEqual(median([10, 2, 8, 4]), 6)
        self.assertEqual(median([1, 2]), 1.5)

    def test_others(self):
        self.assertEqual(mean([5]), 5)
        self.assertEqual(mode([7, 5, 5, 7]), 5)
        self.assertEqual(variance([1, 1, 1]), 0)
