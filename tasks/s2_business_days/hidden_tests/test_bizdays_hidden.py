import unittest

from bizdays import add_business_days, business_days_between


class TestHidden(unittest.TestCase):
    def test_zero_on_saturday(self):
        def scenario():
            return add_business_days('2026-12-19', 0)
        self.assertEqual(scenario(), '2026-12-21')

    def test_negative(self):
        def scenario():
            return add_business_days('2026-12-21', -1)
        self.assertEqual(scenario(), '2026-12-18')

    def test_reversed_range(self):
        def scenario():
            return business_days_between('2026-12-21', '2026-12-14')
        self.assertEqual(scenario(), -5)

    def test_bool_n(self):
        def scenario():
            return add_business_days('2026-12-18', True)
        with self.assertRaises(TypeError):
            scenario()

    def test_bad_holiday(self):
        def scenario():
            return add_business_days('2026-12-18', 1, holidays=('2026/12/25',))
        with self.assertRaises(ValueError):
            scenario()

    def test_basic_format_rejected(self):
        def scenario():
            return business_days_between('20261214', '2026-12-21')
        with self.assertRaises(ValueError):
            scenario()
