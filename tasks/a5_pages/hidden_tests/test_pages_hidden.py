import unittest

from pages import parse_pages


class TestHidden(unittest.TestCase):
    def test_star(self):
        def scenario():
            return parse_pages('*', 2)
        self.assertEqual(scenario(), [1, 2])

    def test_all_uppercase(self):
        def scenario():
            return parse_pages('ALL', 1)
        self.assertEqual(scenario(), [1])

    def test_spaces_inside(self):
        def scenario():
            return parse_pages(' 2 - 4 ', 9)
        self.assertEqual(scenario(), [2, 3, 4])

    def test_page_zero(self):
        def scenario():
            return parse_pages('0', 5)
        with self.assertRaises(ValueError):
            scenario()

    def test_empty(self):
        def scenario():
            return parse_pages('', 5)
        with self.assertRaises(ValueError):
            scenario()

    def test_double_range(self):
        def scenario():
            return parse_pages('1-3-5', 9)
        with self.assertRaises(ValueError):
            scenario()
