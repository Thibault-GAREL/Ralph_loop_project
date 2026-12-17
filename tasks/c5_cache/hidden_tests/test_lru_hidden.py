import unittest

from lru import Cache


class TestHidden(unittest.TestCase):
    def test_expired_removed_before_eviction(self):
        def scenario():
            now = [0.0]
            c = Cache(2, clock=lambda: now[0])
            c.put('a', 1, ttl=1)
            c.put('b', 2)
            now[0] = 2.0
            c.put('c', 3)
            return [c.keys(), c.stats()]
        self.assertEqual(scenario(), [['b', 'c'], {'hits': 0, 'misses': 0, 'evictions': 0, 'expirations': 1}])

    def test_update_moves_to_end(self):
        def scenario():
            c = Cache(2)
            c.put('a', 1)
            c.put('b', 2)
            c.put('a', 10)
            c.put('c', 3)
            return [c.keys(), c.peek('a')]
        self.assertEqual(scenario(), [['a', 'c'], 10])

    def test_len_does_not_count(self):
        def scenario():
            now = [0.0]
            c = Cache(2, clock=lambda: now[0])
            c.put('a', 1, ttl=1)
            now[0] = 3.0
            return [len(c), c.stats(), c.delete('a'), c.stats()]
        self.assertEqual(scenario(), [0, {'hits': 0, 'misses': 0, 'evictions': 0, 'expirations': 0}, False, {'hits': 0, 'misses': 0, 'evictions': 0, 'expirations': 1}])

    def test_resize_evicts_oldest(self):
        def scenario():
            c = Cache(3)
            for k in 'abc':
                c.put(k, k)
            c.resize(1)
            return [c.keys(), c.stats()]
        self.assertEqual(scenario(), [['c'], {'hits': 0, 'misses': 0, 'evictions': 2, 'expirations': 0}])

    def test_bool_ttl(self):
        def scenario():
            Cache(1).put('a', 1, ttl=True)
        with self.assertRaises(ValueError):
            scenario()

    def test_miss_counts(self):
        def scenario():
            c = Cache(1)
            return [c.get('x'), c.get('x', 0), c.stats()]
        self.assertEqual(scenario(), [None, 0, {'hits': 0, 'misses': 2, 'evictions': 0, 'expirations': 0}])
