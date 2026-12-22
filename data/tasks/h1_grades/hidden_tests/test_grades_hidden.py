import unittest

from grades import report


class TestHidden(unittest.TestCase):
    def test_failing_moved_last(self):
        def scenario():
            return report([{'name': 'f', 'marks': [2, 3, 4]}, {'name': 'g', 'marks': [10, 10, 10]}])
        self.assertEqual(scenario(), [('g', 10.0, 'D'), ('f', 3.0, 'F')])

    def test_no_marks(self):
        def scenario():
            return report([{'name': 'h', 'marks': []}])
        self.assertEqual(scenario(), [('h', 0, 'F*')])

    def test_missing_name(self):
        def scenario():
            return report([{'marks': [10]}])
        with self.assertRaises(ValueError):
            scenario()

    def test_none(self):
        def scenario():
            return report(None)
        with self.assertRaises(ValueError):
            scenario()
