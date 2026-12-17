import unittest

from textwrap2 import wrap, justify


class TestVisible(unittest.TestCase):
    def test_wrap_basic(self):
        def scenario():
            return wrap('the quick brown fox jumps over the lazy dog', 10)
        self.assertEqual(scenario(), ['the quick', 'brown fox', 'jumps over', 'the lazy', 'dog'])

    def test_justify_basic(self):
        def scenario():
            return justify('the quick brown fox jumps over the lazy dog', 16)
        self.assertEqual(scenario(), ['the  quick brown', 'fox  jumps  over', 'the lazy dog'])

    def test_paragraphs(self):
        def scenario():
            return wrap('one two\n\n\nthree', 20)
        self.assertEqual(scenario(), ['one two', '', 'three'])

    def test_bad_width(self):
        def scenario():
            return wrap('abc', 0)
        with self.assertRaises(ValueError):
            scenario()
