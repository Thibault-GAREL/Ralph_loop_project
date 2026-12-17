import unittest

from phone import normalize_phone


class TestVisible(unittest.TestCase):
    def test_french_national(self):
        def scenario():
            return normalize_phone('06 12 34 56 78')
        self.assertEqual(scenario(), '+33612345678')

    def test_plus33_with_zero_in_parentheses(self):
        def scenario():
            return normalize_phone('+33 (0)6 12 34 56 78')
        self.assertEqual(scenario(), '+33612345678')

    def test_double_zero_and_dots(self):
        def scenario():
            return normalize_phone('0033 6.12.34.56.78')
        self.assertEqual(scenario(), '+33612345678')

    def test_other_country(self):
        def scenario():
            return normalize_phone('+44 20 7946 0958')
        self.assertEqual(scenario(), '+442079460958')

    def test_double_zero_other_country(self):
        def scenario():
            return normalize_phone('00 1 212-555-0100')
        self.assertEqual(scenario(), '+12125550100')

    def test_too_short(self):
        def scenario():
            return normalize_phone('06 12 34 56')
        with self.assertRaises(ValueError):
            scenario()

    def test_letter(self):
        def scenario():
            return normalize_phone('06-12-34-56-7a')
        with self.assertRaises(ValueError):
            scenario()

    def test_parentheses_only_after_country_code(self):
        def scenario():
            return normalize_phone('(06) 12 34 56 78')
        with self.assertRaises(ValueError):
            scenario()

    def test_no_prefix(self):
        def scenario():
            return normalize_phone('612345678')
        with self.assertRaises(ValueError):
            scenario()
