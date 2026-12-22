import unittest

from pages import parse_pages


class TestHidden(unittest.TestCase):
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
