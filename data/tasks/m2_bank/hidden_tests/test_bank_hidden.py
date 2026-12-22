import unittest

from bank import Bank


class TestHidden(unittest.TestCase):
    def test_step1_negative_overdraft(self):
        def scenario():
            Bank().open('a', overdraft=-1)
        with self.assertRaises(ValueError):
            scenario()

    def test_step1_empty_name(self):
        def scenario():
            Bank().open('')
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_bool_amount(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.deposit('a', True)
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_failed_withdraw_changes_nothing(self):
        def scenario():
            b = Bank()
            b.open('a')
            try:
                b.withdraw('a', 5)
            except RuntimeError:
                pass
            return [b.balance('a'), b.history('a')]
        self.assertEqual(scenario(), [0, []])

    def test_step3_error_order_target_before_amount(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.transfer('a', 'zz', -1)
        with self.assertRaises(KeyError):
            scenario()

    def test_step3_same_account_before_amount(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.transfer('a', 'a', 0)
        with self.assertRaises(ValueError):
            scenario()

    def test_step4_interest_half_even(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.open('b')
            b.deposit('a', 250)
            b.deposit('b', 350)
            b.interest('2')
            return [b.history('a'), b.history('b')]
        self.assertEqual(scenario(), [[('deposit', 250, 250), ('interest', 5, 255)], [('deposit', 350, 350), ('interest', 7, 357)]])

    def test_step4_negative_balance_no_interest(self):
        def scenario():
            b = Bank()
            b.open('a', overdraft=50)
            b.withdraw('a', 10)
            b.interest('5')
            return b.history('a')
        self.assertEqual(scenario(), [('withdraw', 10, -10)])

    def test_step5_undo_open_removes_account(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.undo()
            return b.balance('a')
        with self.assertRaises(KeyError):
            scenario()

    def test_step5_failed_call_not_undoable(self):
        def scenario():
            b = Bank()
            b.open('a')
            try:
                b.withdraw('a', 5)
            except RuntimeError:
                pass
            return b.undo()
        self.assertEqual(scenario(), 'open')

    def test_step5_undo_interest_without_gain(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.interest('1')
            return [b.undo(), b.undo()]
        self.assertEqual(scenario(), ['interest', 'open'])

    def test_step5_nothing_to_undo(self):
        def scenario():
            Bank().undo()
        with self.assertRaises(RuntimeError):
            scenario()
