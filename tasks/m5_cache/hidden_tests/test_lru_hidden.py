import unittest

from lru import Cache


class TestHidden(unittest.TestCase):
    def test_step1_update_moves_to_end(self):
        def scenario():
            c = Cache(2)
            c.put('a', 1)
            c.put('b', 2)
            c.put('a', 10)
            c.put('c', 3)
            return [c.keys(), c.get('a'), len(c)]
        self.assertEqual(scenario(), [['a', 'c'], 10, 2])

    def test_step1_default(self):
        def scenario():
            return Cache(1).get('x', 0)
        self.assertEqual(scenario(), 0)

    def test_step2_delete(self):
        def scenario():
            c = Cache(2)
            c.put('a', 1)
            return [c.delete('a'), c.delete('a'), c.keys()]
        self.assertEqual(scenario(), [True, False, []])

    def test_step3_expired_removed_before_eviction(self):
        def scenario():
            now = [0.0]
            c = Cache(2, clock=lambda: now[0])
            c.put('a', 1, ttl=1)
            c.put('b', 2)
            now[0] = 2.0
            c.put('c', 3)
            return c.keys()
        self.assertEqual(scenario(), ['b', 'c'])

    def test_step3_bool_ttl(self):
        def scenario():
            Cache(1).put('a', 1, ttl=True)
        with self.assertRaises(ValueError):
            scenario()

    def test_step4_resize_bad(self):
        def scenario():
            Cache(3).resize(0)
        with self.assertRaises(ValueError):
            scenario()

    def test_step5_miss_counts(self):
        def scenario():
            c = Cache(1)
            return [c.get('x'), c.get('x', 0), c.stats()]
        self.assertEqual(scenario(), [None, 0, {'hits': 0, 'misses': 2, 'evictions': 0, 'expirations': 0}])

    def test_step5_len_does_not_count(self):
        def scenario():
            now = [0.0]
            c = Cache(2, clock=lambda: now[0])
            c.put('a', 1, ttl=1)
            now[0] = 3.0
            return [len(c), c.stats(), c.delete('a'), c.stats()]
        self.assertEqual(scenario(), [0, {'hits': 0, 'misses': 0, 'evictions': 0, 'expirations': 0}, False, {'hits': 0, 'misses': 0, 'evictions': 0, 'expirations': 1}])
