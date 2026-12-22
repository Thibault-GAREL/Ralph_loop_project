import unittest

from bank import Bank


class TestHidden(unittest.TestCase):
    def test_interest_half_even(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.open('b')
            b.deposit('a', 250)
            b.deposit('b', 350)
            b.interest('2')
            return [b.history('a'), b.history('b')]
        self.assertEqual(scenario(), [[('deposit', 250, 250), ('interest', 5, 255)], [('deposit', 350, 350), ('interest', 7, 357)]])

    def test_undo_open_removes_account(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.undo()
            return b.balance('a')
        with self.assertRaises(KeyError):
            scenario()

    def test_failed_call_not_undoable(self):
        def scenario():
            b = Bank()
            b.open('a')
            try:
                b.withdraw('a', 5)
            except RuntimeError:
                pass
            return b.undo()
        self.assertEqual(scenario(), 'open')

    def test_error_order_target_before_amount(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.transfer('a', 'zz', -1)
        with self.assertRaises(KeyError):
            scenario()

    def test_same_account_before_amount(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.transfer('a', 'a', 0)
        with self.assertRaises(ValueError):
            scenario()

    def test_bool_amount(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.deposit('a', True)
        with self.assertRaises(ValueError):
            scenario()

    def test_undo_interest_without_gain(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.interest('1')
            return [b.undo(), b.undo()]
        self.assertEqual(scenario(), ['interest', 'open'])
