import unittest

from amount import parse_amount


class TestVisible(unittest.TestCase):
    def test_whole_number(self):
        def scenario():
            return parse_amount('12')
        self.assertEqual(scenario(), 1200)

    def test_decimal_comma(self):
        def scenario():
            return parse_amount('12,5')
        self.assertEqual(scenario(), 1250)

    def test_space_thousands_point_decimal_euro(self):
        def scenario():
            return parse_amount('1 234.56 €')
        self.assertEqual(scenario(), 123456)

    def test_point_thousands_comma_decimal(self):
        def scenario():
            return parse_amount('1.234,56')
        self.assertEqual(scenario(), 123456)

    def test_comma_then_three_digits_is_thousands(self):
        def scenario():
            return parse_amount('1,234')
        self.assertEqual(scenario(), 123400)

    def test_currency_prefix_and_minus(self):
        def scenario():
            return parse_amount('EUR -7.05')
        self.assertEqual(scenario(), -705)

    def test_accounting_negative(self):
        def scenario():
            return parse_amount('(12,00)')
        self.assertEqual(scenario(), -1200)

    def test_too_many_decimals(self):
        def scenario():
            return parse_amount('1.2345')
        with self.assertRaises(ValueError):
            scenario()

    def test_bad_grouping(self):
        def scenario():
            return parse_amount('12,5.30')
        with self.assertRaises(ValueError):
            scenario()
