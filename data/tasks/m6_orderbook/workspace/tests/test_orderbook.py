import unittest

from orderbook import OrderBook


class TestVisible(unittest.TestCase):
    def test_step1_best_prices(self):
        def scenario():
            ob = OrderBook()
            ob.submit('buy', 1, 10)
            ob.submit('buy', 2, 12)
            return [ob.submit('sell', 1, 15), ob.best_bid(), ob.best_ask()]
        self.assertEqual(scenario(), [(3, []), 12, 15])

    def test_step1_bad_qty(self):
        def scenario():
            OrderBook().submit('buy', 0, 10)
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_depth(self):
        def scenario():
            ob = OrderBook()
            ob.submit('buy', 1, 10)
            ob.submit('buy', 2, 12)
            ob.submit('buy', 3, 10)
            return ob.depth('buy')
        self.assertEqual(scenario(), [(12, 2), (10, 4)])

    def test_step3_simple_cross(self):
        def scenario():
            ob = OrderBook()
            ob.submit('sell', 5, 101)
            return ob.submit('buy', 3, 102)
        self.assertEqual(scenario(), (2, [(2, 1, 101, 3)]))

    def test_step3_price_time_priority(self):
        def scenario():
            ob = OrderBook()
            ob.submit('sell', 2, 100)
            ob.submit('sell', 2, 99)
            ob.submit('sell', 2, 99)
            return ob.submit('buy', 5, 100)
        self.assertEqual(scenario(), (4, [(4, 2, 99, 2), (4, 3, 99, 2), (4, 1, 100, 1)]))

    def test_step4_market_rest_cancelled(self):
        def scenario():
            ob = OrderBook()
            ob.submit('buy', 1, 50)
            return [ob.submit('sell', 4), ob.depth('sell'), ob.depth('buy')]
        self.assertEqual(scenario(), [(2, [(1, 2, 50, 1)]), [], []])

    def test_step5_cancel(self):
        def scenario():
            ob = OrderBook()
            oid, _ = ob.submit('buy', 1, 10)
            return [ob.cancel(oid), ob.best_bid()]
        self.assertEqual(scenario(), [True, None])
