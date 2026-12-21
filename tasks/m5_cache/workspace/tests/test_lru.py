import unittest

from lru import Cache


class TestVisible(unittest.TestCase):
    def test_step1_lru_eviction(self):
        def scenario():
            c = Cache(2)
            c.put('a', 1)
            c.put('b', 2)
            c.get('a')
            c.put('c', 3)
            return c.keys()
        self.assertEqual(scenario(), ['a', 'c'])

    def test_step1_bad_capacity(self):
        def scenario():
            Cache(0)
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_peek_keeps_order(self):
        def scenario():
            c = Cache(2)
            c.put('a', 1)
            c.put('b', 2)
            c.peek('a')
            c.put('c', 3)
            return c.keys()
        self.assertEqual(scenario(), ['b', 'c'])

    def test_step3_expiry(self):
        def scenario():
            now = [0.0]
            c = Cache(3, clock=lambda: now[0])
            c.put('a', 1, ttl=5)
            now[0] = 5.0
            return c.get('a', 'gone')
        self.assertEqual(scenario(), 'gone')

    def test_step4_resize_evicts_oldest(self):
        def scenario():
            c = Cache(3)
            for k in 'abc':
                c.put(k, k)
            c.resize(1)
            return c.keys()
        self.assertEqual(scenario(), ['c'])

    def test_step5_stats_after_eviction(self):
        def scenario():
            c = Cache(2)
            c.put('a', 1)
            c.put('b', 2)
            c.get('a')
            c.put('c', 3)
            return c.stats()
        self.assertEqual(scenario(), {'hits': 1, 'misses': 0, 'evictions': 1, 'expirations': 0})

    def test_step5_stats_expired(self):
        def scenario():
            now = [0.0]
            c = Cache(3, clock=lambda: now[0])
            c.put('a', 1, ttl=5)
            now[0] = 5.0
            c.get('a', 'gone')
            return c.stats()
        self.assertEqual(scenario(), {'hits': 0, 'misses': 1, 'evictions': 0, 'expirations': 1})
