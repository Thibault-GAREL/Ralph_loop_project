import unittest

from roman import from_roman, to_roman


class TestRoman(unittest.TestCase):
    def test_to_roman_basic(self):
        self.assertEqual(to_roman(1), "I")
        self.assertEqual(to_roman(4), "IV")
        self.assertEqual(to_roman(1994), "MCMXCIV")

    def test_from_roman_basic(self):
        self.assertEqual(from_roman("IX"), 9)
        self.assertEqual(from_roman("MMXXVI"), 2026)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            to_roman(0)
        with self.assertRaises(ValueError):
            from_roman("IIII")
