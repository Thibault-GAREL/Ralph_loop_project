import unittest

from duration import parse_duration


class TestDurationHidden(unittest.TestCase):
    def test_values(self):
        self.assertEqual(parse_duration("15"), 900)
        self.assertEqual(parse_duration("1d2h"), 93600)
        self.assertEqual(parse_duration("3M"), 180)
        self.assertEqual(parse_duration("0.5d"), 43200)

    def test_invalid(self):
        for text in ("   ", "3x", "5s3m"):
            with self.assertRaises(ValueError, msg=text):
                parse_duration(text)
