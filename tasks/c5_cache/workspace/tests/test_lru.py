import unittest

from lru import Cache


class TestVisible(unittest.TestCase):
    def test_lru_eviction(self):
        def scenario():
            c = Cache(2)
            c.put('a', 1)
            c.put('b', 2)
            c.get('a')
            c.put('c', 3)
            return [c.keys(), c.stats()]
        self.assertEqual(scenario(), [['a', 'c'], {'hits': 1, 'misses': 0, 'evictions': 1, 'expirations': 0}])

    def test_expiry(self):
        def scenario():
            now = [0.0]
            c = Cache(3, clock=lambda: now[0])
            c.put('a', 1, ttl=5)
            now[0] = 5.0
            return [c.get('a', 'gone'), c.stats()]
        self.assertEqual(scenario(), ['gone', {'hits': 0, 'misses': 1, 'evictions': 0, 'expirations': 1}])

    def test_peek_keeps_order(self):
        def scenario():
            c = Cache(2)
            c.put('a', 1)
            c.put('b', 2)
            c.peek('a')
            c.put('c', 3)
            return c.keys()
        self.assertEqual(scenario(), ['b', 'c'])

    def test_bad_capacity(self):
        def scenario():
            Cache(0)
        with self.assertRaises(ValueError):
            scenario()
