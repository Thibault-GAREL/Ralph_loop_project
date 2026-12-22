import unittest

from inventory import Inventory


class TestHidden(unittest.TestCase):
    def test_step1_merge_only_with_newest(self):
        def scenario():
            inv = Inventory()
            inv.receive('a', 1, 5)
            inv.receive('a', 1, 6)
            inv.receive('a', 1, 5)
            return inv.lots('a')
        self.assertEqual(scenario(), [(1, 5), (1, 6), (1, 5)])

    def test_step1_bool_qty(self):
        def scenario():
            Inventory().receive('a', True, 1)
        with self.assertRaises(ValueError):
            scenario()

    def test_step1_unknown_stock_zero(self):
        def scenario():
            return Inventory().stock('ghost')
        self.assertEqual(scenario(), 0)

    def test_step1_empty_sku_lots(self):
        def scenario():
            Inventory().lots('')
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_failed_ship_changes_nothing(self):
        def scenario():
            inv = Inventory()
            inv.receive('a', 2, 5)
            try:
                inv.ship('a', 9)
            except RuntimeError:
                pass
            return [inv.stock('a'), inv.lots('a')]
        self.assertEqual(scenario(), [2, [(2, 5)]])

    def test_step2_ship_zero(self):
        def scenario():
            inv = Inventory()
            inv.receive('a', 2, 5)
            inv.ship('a', 0)
        with self.assertRaises(ValueError):
            scenario()

    def test_step3_merge_after_write_off(self):
        def scenario():
            inv = Inventory()
            inv.receive('a', 2, 5)
            inv.receive('a', 2, 7)
            inv.write_off('a', 2)
            inv.receive('a', 1, 5)
            return inv.lots('a')
        self.assertEqual(scenario(), [(3, 5)])

    def test_step4_value_after_ship(self):
        def scenario():
            inv = Inventory()
            inv.receive('a', 2, 5)
            inv.receive('a', 2, 9)
            inv.ship('a', 3)
            return [inv.value('a'), inv.value('ghost')]
        self.assertEqual(scenario(), [9, 0])

    def test_step5_minimum_zero_removes(self):
        def scenario():
            inv = Inventory()
            inv.set_minimum('a', 3)
            inv.set_minimum('a', 0)
            return inv.alerts()
        self.assertEqual(scenario(), [])

    def test_step5_negative_minimum(self):
        def scenario():
            Inventory().set_minimum('a', -1)
        with self.assertRaises(ValueError):
            scenario()
