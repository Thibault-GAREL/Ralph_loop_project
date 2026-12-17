import unittest

from phone import normalize_phone


class TestHidden(unittest.TestCase):
    def test_landline(self):
        def scenario():
            return normalize_phone('01.23.45.67.89')
        self.assertEqual(scenario(), '+33123456789')

    def test_plus33_too_short(self):
        def scenario():
            return normalize_phone('+33 6 12 34 56 7')
        with self.assertRaises(ValueError):
            scenario()

    def test_plus33_landline(self):
        def scenario():
            return normalize_phone('+33 1 23 45 67 89')
        self.assertEqual(scenario(), '+33123456789')

    def test_germany(self):
        def scenario():
            return normalize_phone('+49 30 1234567')
        self.assertEqual(scenario(), '+49301234567')

    def test_switzerland_double_zero(self):
        def scenario():
            return normalize_phone('00 41 44 668 18 00')
        self.assertEqual(scenario(), '+41446681800')

    def test_usa_plus(self):
        def scenario():
            return normalize_phone('+1 212 555 0100')
        self.assertEqual(scenario(), '+12125550100')
