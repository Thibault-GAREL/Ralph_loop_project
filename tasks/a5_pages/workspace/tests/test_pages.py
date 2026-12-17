import unittest

from pages import parse_pages


class TestVisible(unittest.TestCase):
    def test_ranges_and_single(self):
        def scenario():
            return parse_pages('1-3,5', 10)
        self.assertEqual(scenario(), [1, 2, 3, 5])

    def test_sorted_without_duplicates(self):
        def scenario():
            return parse_pages('5, 3, 3', 10)
        self.assertEqual(scenario(), [3, 5])

    def test_open_end(self):
        def scenario():
            return parse_pages('8-', 10)
        self.assertEqual(scenario(), [8, 9, 10])

    def test_open_start(self):
        def scenario():
            return parse_pages('-2', 10)
        self.assertEqual(scenario(), [1, 2])

    def test_all_pages(self):
        def scenario():
            return parse_pages('all', 3)
        self.assertEqual(scenario(), [1, 2, 3])

    def test_reversed(self):
        def scenario():
            return parse_pages('5-3', 10)
        with self.assertRaises(ValueError):
            scenario()

    def test_beyond_last_page(self):
        def scenario():
            return parse_pages('11', 10)
        with self.assertRaises(ValueError):
            scenario()

    def test_empty_part(self):
        def scenario():
            return parse_pages('1,,2', 10)
        with self.assertRaises(ValueError):
            scenario()
