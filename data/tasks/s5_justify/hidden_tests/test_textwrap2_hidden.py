import unittest

from textwrap2 import wrap, justify


class TestHidden(unittest.TestCase):
    def test_long_word(self):
        def scenario():
            return wrap('ab abcdefghij cd', 4)
        self.assertEqual(scenario(), ['ab', 'abcd', 'efgh', 'ij', 'cd'])

    def test_long_word_exact_multiple(self):
        def scenario():
            return wrap('x abcdefgh y', 4)
        self.assertEqual(scenario(), ['x', 'abcd', 'efgh', 'y'])

    def test_extra_spaces_left(self):
        def scenario():
            return justify('a b c d e f', 8)
        self.assertEqual(scenario(), ['a  b c d', 'e f'])

    def test_whitespace_only_line(self):
        def scenario():
            return justify('aa bb cc dd\n   \nee', 5)
        self.assertEqual(scenario(), ['aa bb', 'cc dd', '', 'ee'])

    def test_no_words(self):
        def scenario():
            return wrap('  \n \t ', 5)
        self.assertEqual(scenario(), [])

    def test_bool_width(self):
        def scenario():
            return wrap('a', True)
        with self.assertRaises(ValueError):
            scenario()
