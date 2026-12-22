import unittest

from intervals import merge, total_length, intersect, subtract


class TestVisible(unittest.TestCase):
    def test_overlapping_unsorted(self):
        def scenario():
            return merge([(5, 8), (1, 4), (3, 6)])
        self.assertEqual(scenario(), [(1, 8)])

    def test_touching_intervals(self):
        def scenario():
            return merge([(1, 3), (3, 5)])
        self.assertEqual(scenario(), [(1, 3), (3, 5)])

    def test_total_length(self):
        def scenario():
            return total_length([(0, 10), (5, 15), (20, 21)])
        self.assertEqual(scenario(), 16)

    def test_subtract(self):
        def scenario():
            return subtract([(0, 10)], [(2, 4), (6, 7)])
        self.assertEqual(scenario(), [(0, 2), (4, 6), (7, 10)])
