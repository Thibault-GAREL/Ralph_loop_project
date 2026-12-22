import unittest

from inventory import Inventory


class TestHidden(unittest.TestCase):
    def test_write_off_newest(self):
        def scenario():
            inv = Inventory()
            inv.receive('a', 5, 10)
            inv.receive('a', 5, 20)
            return [inv.write_off('a', 7), inv.lots('a')]
        self.assertEqual(scenario(), [120, [(3, 10)]])

    def test_merge_only_with_newest(self):
        def scenario():
            inv = Inventory()
            inv.receive('a', 1, 5)
            inv.receive('a', 1, 6)
            inv.receive('a', 1, 5)
            return inv.lots('a')
        self.assertEqual(scenario(), [(1, 5), (1, 6), (1, 5)])

    def test_merge_after_shipping(self):
        def scenario():
            inv = Inventory()
            inv.receive('a', 2, 5)
            inv.receive('a', 2, 7)
            inv.write_off('a', 2)
            inv.receive('a', 1, 5)
            return inv.lots('a')
        self.assertEqual(scenario(), [(3, 5)])

    def test_failed_ship_changes_nothing(self):
        def scenario():
            inv = Inventory()
            inv.receive('a', 2, 5)
            try:
                inv.ship('a', 9)
            except RuntimeError:
                pass
            return [inv.stock('a'), inv.value()]
        self.assertEqual(scenario(), [2, 10])

    def test_unknown_stock_zero(self):
        def scenario():
            return Inventory().stock('ghost')
        self.assertEqual(scenario(), 0)

    def test_bool_qty(self):
        def scenario():
            Inventory().receive('a', True, 1)
        with self.assertRaises(ValueError):
            scenario()

    def test_minimum_zero_removes(self):
        def scenario():
            inv = Inventory()
            inv.set_minimum('a', 3)
            inv.set_minimum('a', 0)
            return inv.alerts()
        self.assertEqual(scenario(), [])
