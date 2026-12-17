import unittest

from restock import plan


class TestHidden(unittest.TestCase):
    def test_window_of_28_days(self):
        def scenario():
            return plan({'a': 10}, {'a': [100] * 10 + [1] * 28})
        self.assertEqual(scenario(), [])

    def test_no_history(self):
        def scenario():
            return plan({'a': 0}, {})
        self.assertEqual(scenario(), [])

    def test_negative_stock(self):
        def scenario():
            return plan({'a': -1}, {'a': [1]})
        with self.assertRaises(ValueError):
            scenario()

    def test_rounding_to_multiple(self):
        def scenario():
            return plan({'a': 1}, {'a': [1.3]}, lead=5)
        self.assertEqual(scenario(), [{'sku': 'a', 'order': 10, 'priority': 'urgent'}])
