import unittest

from money import round_half_even, split_bill, format_money, convert


class TestHidden(unittest.TestCase):
    def test_tie_odd_goes_up(self):
        def scenario():
            return round_half_even('3.5', 0)
        self.assertEqual(scenario(), '4')

    def test_negative_tie(self):
        def scenario():
            return round_half_even('-2.5', 0)
        self.assertEqual(scenario(), '-2')

    def test_pad_places(self):
        def scenario():
            return round_half_even('1.2', 3)
        self.assertEqual(scenario(), '1.200')

    def test_convert_tie(self):
        def scenario():
            return convert(1000, '1.0825')
        self.assertEqual(scenario(), 1082)

    def test_split_by_zero(self):
        def scenario():
            return split_bill(5, 0)
        with self.assertRaises(ValueError):
            scenario()

    def test_format_negative_small(self):
        def scenario():
            return format_money(-5)
        self.assertEqual(scenario(), '-0,05 €')
