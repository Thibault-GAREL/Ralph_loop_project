import unittest

from bank import Bank


class TestVisible(unittest.TestCase):
    def test_step1_new_account(self):
        def scenario():
            b = Bank()
            b.open('a')
            return [b.balance('a'), b.history('a')]
        self.assertEqual(scenario(), [0, []])

    def test_step1_duplicate_account(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.open('a')
        with self.assertRaises(ValueError):
            scenario()

    def test_step1_unknown_account(self):
        def scenario():
            Bank().balance('nobody')
        with self.assertRaises(KeyError):
            scenario()

    def test_step2_deposit_withdraw(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.deposit('a', 500)
            b.withdraw('a', 200)
            return [b.balance('a'), b.history('a')]
        self.assertEqual(scenario(), [300, [('deposit', 500, 500), ('withdraw', 200, 300)]])

    def test_step2_overdraft_limit(self):
        def scenario():
            b = Bank()
            b.open('a', overdraft=100)
            b.withdraw('a', 100)
            b.withdraw('a', 1)
        with self.assertRaises(RuntimeError):
            scenario()

    def test_step3_transfer(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.open('b')
            b.deposit('a', 1000)
            b.transfer('a', 'b', 250)
            return [b.history('a'), b.history('b')]
        self.assertEqual(scenario(), [[('deposit', 1000, 1000), ('transfer_out', 250, 750)], [('transfer_in', 250, 250)]])

    def test_step4_simple_interest(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.deposit('a', 1000)
            b.interest('1.5')
            return b.history('a')
        self.assertEqual(scenario(), [('deposit', 1000, 1000), ('interest', 15, 1015)])

    def test_step4_bad_rate(self):
        def scenario():
            Bank().interest('0')
        with self.assertRaises(ValueError):
            scenario()

    def test_step5_undo_twice(self):
        def scenario():
            b = Bank()
            b.open('a')
            b.deposit('a', 10)
            b.deposit('a', 20)
            return [b.undo(), b.undo(), b.balance('a')]
        self.assertEqual(scenario(), ['deposit', 'deposit', 0])
