import unittest

from humanize import humanize


class TestVisible(unittest.TestCase):
    def test_just_now(self):
        def scenario():
            return humanize(3)
        self.assertEqual(scenario(), 'just now')

    def test_seconds(self):
        def scenario():
            return humanize(42)
        self.assertEqual(scenario(), '42 seconds ago')

    def test_one_minute(self):
        def scenario():
            return humanize(60)
        self.assertEqual(scenario(), '1 minutes ago')

    def test_future_hours(self):
        def scenario():
            return humanize(-7200)
        self.assertEqual(scenario(), 'in 2 hours')

    def test_yesterday(self):
        def scenario():
            return humanize(90000)
        self.assertEqual(scenario(), 'yesterday')
