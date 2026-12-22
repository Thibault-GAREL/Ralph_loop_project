import unittest

from csvrow import parse_row


class TestVisible(unittest.TestCase):
    def test_comma_and_spaces(self):
        def scenario():
            return parse_row('a,b, c ')
        self.assertEqual(scenario(), ['a', 'b', 'c'])

    def test_semicolon_detected(self):
        def scenario():
            return parse_row('a;"b;c";d')
        self.assertEqual(scenario(), ['a', 'b;c', 'd'])

    def test_semicolon_inside_quotes_only(self):
        def scenario():
            return parse_row('"x;y",z')
        self.assertEqual(scenario(), ['x;y', 'z'])

    def test_doubled_quotes(self):
        def scenario():
            return parse_row('"he said ""hi"""')
        self.assertEqual(scenario(), ['he said "hi"'])

    def test_empty_unquoted_is_none(self):
        def scenario():
            return parse_row('a,,b')
        self.assertEqual(scenario(), ['a', None, 'b'])

    def test_empty_quoted_is_empty_string(self):
        def scenario():
            return parse_row('"",x')
        self.assertEqual(scenario(), ['', 'x'])

    def test_quoted_spaces_kept(self):
        def scenario():
            return parse_row('" x ",y')
        self.assertEqual(scenario(), [' x ', 'y'])

    def test_unterminated(self):
        def scenario():
            return parse_row('"abc')
        with self.assertRaises(ValueError):
            scenario()

    def test_text_after_closing_quote(self):
        def scenario():
            return parse_row('"a"x,b')
        with self.assertRaises(ValueError):
            scenario()

    def test_quote_inside_plain_field(self):
        def scenario():
            return parse_row('a"b,c')
        with self.assertRaises(ValueError):
            scenario()
