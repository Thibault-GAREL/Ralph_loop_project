import unittest

from inventory import Inventory


class TestVisible(unittest.TestCase):
    def test_fifo_cost(self):
        def scenario():
            inv = Inventory()
            inv.receive('pen', 10, 100)
            inv.receive('pen', 10, 150)
            return [inv.ship('pen', 15), inv.lots('pen')]
        self.assertEqual(scenario(), [1750, [(5, 150)]])

    def test_merge_same_cost(self):
        def scenario():
            inv = Inventory()
            inv.receive('a', 2, 5)
            inv.receive('a', 3, 5)
            return inv.lots('a')
        self.assertEqual(scenario(), [(5, 5)])

    def test_not_enough(self):
        def scenario():
            inv = Inventory()
            inv.receive('a', 2, 5)
            inv.ship('a', 3)
        with self.assertRaises(RuntimeError):
            scenario()

    def test_alerts(self):
        def scenario():
            inv = Inventory()
            inv.set_minimum('b', 5)
            inv.set_minimum('a', 1)
            inv.receive('a', 1, 0)
            return inv.alerts()
        self.assertEqual(scenario(), ['b'])
