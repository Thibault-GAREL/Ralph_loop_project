import unittest

from inventory import Inventory


class TestVisible(unittest.TestCase):
    def test_step1_merge_same_cost(self):
        def scenario():
            inv = Inventory()
            inv.receive('a', 2, 5)
            inv.receive('a', 3, 5)
            return [inv.lots('a'), inv.stock('a')]
        self.assertEqual(scenario(), [[(5, 5)], 5])

    def test_step1_bad_qty(self):
        def scenario():
            Inventory().receive('a', 0, 5)
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_fifo_cost(self):
        def scenario():
            inv = Inventory()
            inv.receive('pen', 10, 100)
            inv.receive('pen', 10, 150)
            return [inv.ship('pen', 15), inv.lots('pen')]
        self.assertEqual(scenario(), [1750, [(5, 150)]])

    def test_step2_not_enough(self):
        def scenario():
            inv = Inventory()
            inv.receive('a', 2, 5)
            inv.ship('a', 3)
        with self.assertRaises(RuntimeError):
            scenario()

    def test_step3_write_off_newest(self):
        def scenario():
            inv = Inventory()
            inv.receive('a', 5, 10)
            inv.receive('a', 5, 20)
            return [inv.write_off('a', 7), inv.lots('a')]
        self.assertEqual(scenario(), [120, [(3, 10)]])

    def test_step4_value(self):
        def scenario():
            inv = Inventory()
            inv.receive('a', 2, 5)
            inv.receive('b', 1, 7)
            return [inv.value('a'), inv.value()]
        self.assertEqual(scenario(), [10, 17])

    def test_step5_alerts(self):
        def scenario():
            inv = Inventory()
            inv.set_minimum('b', 5)
            inv.set_minimum('a', 1)
            inv.receive('a', 1, 0)
            return inv.alerts()
        self.assertEqual(scenario(), ['b'])
