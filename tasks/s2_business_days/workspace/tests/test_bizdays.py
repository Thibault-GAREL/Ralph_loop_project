import unittest

from bizdays import add_business_days, business_days_between


class TestVisible(unittest.TestCase):
    def test_friday_plus_one(self):
        def scenario():
            return add_business_days('2026-12-18', 1)
        self.assertEqual(scenario(), '2026-12-21')

    def test_with_holiday(self):
        def scenario():
            return add_business_days('2026-12-24', 1, holidays=('2026-12-25',))
        self.assertEqual(scenario(), '2026-12-28')

    def test_count_one_week(self):
        def scenario():
            return business_days_between('2026-12-14', '2026-12-21')
        self.assertEqual(scenario(), 5)

    def test_bad_date(self):
        def scenario():
            return add_business_days('2026-02-30', 1)
        with self.assertRaises(ValueError):
            scenario()
