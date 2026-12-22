import unittest

from duration import parse_duration


class TestDuration(unittest.TestCase):
    def test_units(self):
        self.assertEqual(parse_duration("45s"), 45)
        self.assertEqual(parse_duration("2d"), 172800)
        self.assertEqual(parse_duration(" 2H "), 7200)

    def test_bare_number_is_minutes(self):
        self.assertEqual(parse_duration("90"), 5400)

    def test_hours_then_bare_minutes(self):
        self.assertEqual(parse_duration("1h30"), 5400)

    def test_combined_with_spaces(self):
        self.assertEqual(parse_duration("1h 30m"), 5400)

    def test_decimals(self):
        self.assertEqual(parse_duration("1.5h"), 5400)

    def test_invalid(self):
        for text in ("", "abc", "-5", "1h2h", "30m1h"):
            with self.assertRaises(ValueError, msg=text):
                parse_duration(text)
