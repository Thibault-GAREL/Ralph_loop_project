import unittest

from duration import parse_duration


class TestDurationScoring(unittest.TestCase):
    def test_values(self):
        cases = {
            "2d 4h": 187200, "1H30": 5400, "1h 15m 30s": 4530, "1.5": 90, "120": 7200,
            "10s": 10, "1d": 86400, "2h45": 9900, "0.25h": 900, "1D 1H 1M 1S": 90061,
            "  5m  ": 300, "1h0": 3600,
        }
        for text, seconds in cases.items():
            self.assertEqual(parse_duration(text), seconds, msg=text)

    def test_returns_int(self):
        self.assertIsInstance(parse_duration("1.5h"), int)
        self.assertIsInstance(parse_duration("90"), int)

    def test_invalid(self):
        for text in ("", "   ", "h", "3x", "1hh", "-1h", "1h30m2h", "5s3m", "1m1d", "two hours", "1h-30"):
            with self.assertRaises(ValueError, msg=text):
                parse_duration(text)
