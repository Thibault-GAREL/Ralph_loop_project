import unittest

from logsummary import summarize


class TestHidden(unittest.TestCase):
    def test_duplicate_errors_once(self):
        def scenario():
            return summarize(['a ERROR 1 boom', 'b ERROR 2 boom', 'c error 3 other'])
        self.assertEqual(scenario(), {'counts': {'ERROR': 3}, 'slow': 0, 'mean_ms': 2.0, 'errors': ['boom', 'other']})

    def test_negative_duration(self):
        def scenario():
            return summarize(['a INFO -5 x'])
        with self.assertRaises(ValueError):
            scenario()

    def test_short_line(self):
        def scenario():
            return summarize(['a INFO 5'])
        with self.assertRaises(ValueError):
            scenario()

    def test_six_errors_kept_five(self):
        def scenario():
            return summarize([f't ERROR 1 e{k}' for k in range(6)])
        self.assertEqual(scenario(), {'counts': {'ERROR': 6}, 'slow': 0, 'mean_ms': 1.0, 'errors': ['e0', 'e1', 'e2', 'e3', 'e4']})
