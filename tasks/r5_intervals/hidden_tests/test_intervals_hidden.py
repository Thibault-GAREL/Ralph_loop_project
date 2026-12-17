import unittest

from intervals import merge, total_length, intersect, subtract


class TestHidden(unittest.TestCase):
    def test_touching_reversed(self):
        def scenario():
            return merge([(5, 8), (2, 5)])
        self.assertEqual(scenario(), [(2, 8)])

    def test_total_length_touching(self):
        def scenario():
            return total_length([(0, 2), (2, 4)])
        self.assertEqual(scenario(), 4)

    def test_intersect(self):
        def scenario():
            return intersect([(0, 5), (10, 15)], [(3, 12)])
        self.assertEqual(scenario(), [(3, 5), (10, 12)])

    def test_empty_interval(self):
        def scenario():
            return merge([(3, 3)])
        with self.assertRaises(ValueError):
            scenario()

    def test_subtract_everything(self):
        def scenario():
            return subtract([(1, 4)], [(0, 9)])
        self.assertEqual(scenario(), [])

    def test_empty_list(self):
        def scenario():
            return intersect([], [(1, 2)])
        self.assertEqual(scenario(), [])
