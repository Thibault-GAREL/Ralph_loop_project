import unittest

from humanize import humanize


class TestHidden(unittest.TestCase):
    def test_still_one_minute(self):
        def scenario():
            return humanize(119)
        self.assertEqual(scenario(), '1 minute ago')

    def test_one_hour(self):
        def scenario():
            return humanize(3600)
        self.assertEqual(scenario(), '1 hour ago')

    def test_tomorrow(self):
        def scenario():
            return humanize(-86400)
        self.assertEqual(scenario(), 'tomorrow')

    def test_one_month(self):
        def scenario():
            return humanize(40 * 86400)
        self.assertEqual(scenario(), '1 month ago')

    def test_one_year_future(self):
        def scenario():
            return humanize(-400 * 86400)
        self.assertEqual(scenario(), 'in 1 year')

    def test_bool_rejected(self):
        def scenario():
            return humanize(True)
        with self.assertRaises(TypeError):
            scenario()
