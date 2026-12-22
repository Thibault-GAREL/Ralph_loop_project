import unittest

from orderbook import OrderBook


class TestHidden(unittest.TestCase):
    def test_step1_bool_price(self):
        def scenario():
            OrderBook().submit('sell', 1, True)
        with self.assertRaises(ValueError):
            scenario()

    def test_step1_bad_side(self):
        def scenario():
            OrderBook().submit('hold', 1, 10)
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_depth_sell(self):
        def scenario():
            ob = OrderBook()
            ob.submit('sell', 1, 20)
            ob.submit('sell', 4, 18)
            return [ob.depth('sell'), ob.depth('buy')]
        self.assertEqual(scenario(), [[(18, 4), (20, 1)], []])

    def test_step2_depth_bad_side(self):
        def scenario():
            OrderBook().depth('both')
        with self.assertRaises(ValueError):
            scenario()

    def test_step3_limit_not_crossing(self):
        def scenario():
            ob = OrderBook()
            ob.submit('sell', 1, 105)
            return [ob.submit('buy', 1, 104), ob.best_bid(), ob.best_ask()]
        self.assertEqual(scenario(), [(2, []), 104, 105])

    def test_step3_partial_keeps_priority(self):
        def scenario():
            ob = OrderBook()
            ob.submit('buy', 5, 10)
            ob.submit('buy', 5, 10)
            ob.submit('sell', 3, 10)
            return ob.submit('sell', 4, 9)
        self.assertEqual(scenario(), (4, [(1, 4, 10, 2), (2, 4, 10, 2)]))

    def test_step3_sell_takes_highest_bid(self):
        def scenario():
            ob = OrderBook()
            ob.submit('buy', 1, 98)
            ob.submit('buy', 1, 99)
            return ob.submit('sell', 2, 97)
        self.assertEqual(scenario(), (3, [(2, 3, 99, 1), (1, 3, 98, 1)]))

    def test_step4_market_id_counts(self):
        def scenario():
            ob = OrderBook()
            ob.submit('sell', 1)
            return ob.submit('buy', 1, 5)[0]
        self.assertEqual(scenario(), 2)

    def test_step5_cancel_twice(self):
        def scenario():
            ob = OrderBook()
            oid, _ = ob.submit('buy', 1, 10)
            return [ob.cancel(oid), ob.cancel(oid), ob.cancel(99)]
        self.assertEqual(scenario(), [True, False, False])

    def test_step5_cancel_filled(self):
        def scenario():
            ob = OrderBook()
            ob.submit('sell', 1, 10)
            ob.submit('buy', 1, 10)
            return ob.cancel(1)
        self.assertEqual(scenario(), False)
