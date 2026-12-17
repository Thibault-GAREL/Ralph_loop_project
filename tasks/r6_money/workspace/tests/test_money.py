import unittest

from money import round_half_even, split_bill, format_money, convert


class TestVisible(unittest.TestCase):
    def test_round_three_places(self):
        def scenario():
            return round_half_even('1.0051', 2)
        self.assertEqual(scenario(), '1.01')

    def test_tie_goes_to_even(self):
        def scenario():
            return round_half_even('2.5', 0)
        self.assertEqual(scenario(), '3')

    def test_split_bill(self):
        def scenario():
            return split_bill(100, 3)
        self.assertEqual(scenario(), [34, 33, 33])

    def test_format_money(self):
        def scenario():
            return format_money(123456)
        self.assertEqual(scenario(), '1 234,56 €')
