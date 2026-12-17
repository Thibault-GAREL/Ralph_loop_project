import unittest

from restock import plan


class TestVisible(unittest.TestCase):
    def test_urgent_and_normal(self):
        def scenario():
            return plan({'a': 2, 'b': 30}, {'a': [3, 3, 3], 'b': [4, 4]})
        self.assertEqual(scenario(), [{'sku': 'a', 'order': 30, 'priority': 'urgent'}, {'sku': 'b', 'order': 10, 'priority': 'normal'}])

    def test_enough_stock(self):
        def scenario():
            return plan({'a': 100}, {'a': [1, 2]})
        self.assertEqual(scenario(), [])

    def test_minimum_order(self):
        def scenario():
            return plan({'a': 0}, {'a': [0.1]}, lead=2)
        self.assertEqual(scenario(), [{'sku': 'a', 'order': 5, 'priority': 'urgent'}])

    def test_bad_lead(self):
        def scenario():
            return plan({}, {}, lead=0)
        with self.assertRaises(ValueError):
            scenario()
