import unittest

from roman import from_roman, to_roman


class TestRomanScoring(unittest.TestCase):
    def test_round_trip_full_range(self):
        seen = set()
        for n in range(1, 4000):
            s = to_roman(n)
            self.assertNotIn(s, seen)
            seen.add(s)
            self.assertEqual(from_roman(s), n)

    def test_known_values(self):
        known = {2: "II", 14: "XIV", 49: "XLIX", 99: "XCIX", 444: "CDXLIV", 1666: "MDCLXVI", 2421: "MMCDXXI"}
        for n, s in known.items():
            self.assertEqual(to_roman(n), s)

    def test_out_of_range(self):
        for n in (0, -7, 4000, 10000):
            with self.assertRaises(ValueError):
                to_roman(n)

    def test_non_canonical(self):
        for s in ("", "IIII", "VV", "LL", "DD", "MMMM", "IC", "IL", "XM", "VX", "IIV", "XXL", "iv", "ABC", "I V"):
            with self.assertRaises(ValueError, msg=s):
                from_roman(s)
