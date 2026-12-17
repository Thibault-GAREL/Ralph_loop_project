import unittest

from grades import report


class TestVisible(unittest.TestCase):
    def test_basic(self):
        def scenario():
            return report([{'name': 'ana', 'marks': [15, 17, 16]}, {'name': 'bo', 'marks': [8, 9, 7]}])
        self.assertEqual(scenario(), [('ana', 16.0, 'A'), ('bo', 8.0, 'F')])

    def test_bonus_capped(self):
        def scenario():
            return report([{'name': 'cy', 'marks': [20, 20, 20], 'bonus': True}])
        self.assertEqual(scenario(), [('cy', 20, 'A')])

    def test_star_few_marks(self):
        def scenario():
            return report([{'name': 'di', 'marks': [12]}])
        self.assertEqual(scenario(), [('di', 12.0, 'C*')])

    def test_bad_mark(self):
        def scenario():
            return report([{'name': 'ed', 'marks': [21]}])
        with self.assertRaises(ValueError):
            scenario()
