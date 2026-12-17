import unittest

from roman import from_roman, to_roman


class TestRomanHidden(unittest.TestCase):
    def test_values(self):
        for n, s in [(3, "III"), (40, "XL"), (90, "XC"), (400, "CD"), (944, "CMXLIV"), (3999, "MMMCMXCIX")]:
            self.assertEqual(to_roman(n), s)
            self.assertEqual(from_roman(s), n)

    def test_invalid(self):
        for n in (-1, 4000):
            with self.assertRaises(ValueError):
                to_roman(n)
        for s in ("", "VV", "IC", "iv"):
            with self.assertRaises(ValueError):
                from_roman(s)
