import unittest

from csvrow import parse_row


class TestHidden(unittest.TestCase):
    def test_numbers_stay_text(self):
        def scenario():
            return parse_row('1;2;3')
        self.assertEqual(scenario(), ['1', '2', '3'])

    def test_trailing_delimiter(self):
        def scenario():
            return parse_row('a,b,')
        self.assertEqual(scenario(), ['a', 'b', None])

    def test_space_after_quote(self):
        def scenario():
            return parse_row('"a" ,b')
        self.assertEqual(scenario(), ['a', 'b'])

    def test_text_after_quote_semicolon(self):
        def scenario():
            return parse_row('"q" z;w')
        with self.assertRaises(ValueError):
            scenario()

    def test_stray_quote_end(self):
        def scenario():
            return parse_row('a;b"')
        with self.assertRaises(ValueError):
            scenario()

    def test_only_spaces(self):
        def scenario():
            return parse_row(' ; ')
        self.assertEqual(scenario(), [None, None])
