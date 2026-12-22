import unittest

from logsummary import summarize


class TestVisible(unittest.TestCase):
    def test_basic(self):
        def scenario():
            return summarize(['t1 info 120 started', 't2 ERROR 1500 disk full', '# comment', ''])
        self.assertEqual(scenario(), {'counts': {'INFO': 1, 'ERROR': 1}, 'slow': 1, 'mean_ms': 810.0, 'errors': ['disk full']})

    def test_long_error_cut(self):
        def scenario():
            return summarize(['t1 error 10 ' + 'x' * 50])
        self.assertEqual(scenario(), {'counts': {'ERROR': 1}, 'slow': 0, 'mean_ms': 10.0, 'errors': ['xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx...']})

    def test_bad_level(self):
        def scenario():
            return summarize(['t1 TRACE 5 hello'])
        with self.assertRaises(ValueError):
            scenario()

    def test_empty(self):
        def scenario():
            return summarize([])
        self.assertEqual(scenario(), {'counts': {}, 'slow': 0, 'mean_ms': 0, 'errors': []})
