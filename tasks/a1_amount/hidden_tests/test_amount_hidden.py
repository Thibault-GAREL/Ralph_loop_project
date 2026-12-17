import unittest

from amount import parse_amount


class TestHidden(unittest.TestCase):
    def test_dollars_millions(self):
        def scenario():
            return parse_amount('$1,000,000')
        self.assertEqual(scenario(), 100000000)

    def test_leading_zero_comma(self):
        def scenario():
            return parse_amount('0,5')
        self.assertEqual(scenario(), 50)

    def test_space_thousands_only(self):
        def scenario():
            return parse_amount('1 000')
        self.assertEqual(scenario(), 100000)

    def test_points_bad_groups(self):
        def scenario():
            return parse_amount('12.3.4')
        with self.assertRaises(ValueError):
            scenario()

    def test_negative_parenthesis_currency(self):
        def scenario():
            return parse_amount('(5 €)')
        self.assertEqual(scenario(), -500)

    def test_letters(self):
        def scenario():
            return parse_amount('abc')
        with self.assertRaises(ValueError):
            scenario()
