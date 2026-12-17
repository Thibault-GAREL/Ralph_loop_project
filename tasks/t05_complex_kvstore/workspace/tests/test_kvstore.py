import subprocess
import sys
import unittest

from kvstore import KVStore


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


class TestKVStore(unittest.TestCase):
    def test_set_get_delete(self):
        store = KVStore()
        store.set("a", "1")
        self.assertEqual(store.get("a"), "1")
        self.assertTrue(store.delete("a"))
        self.assertIsNone(store.get("a"))

    def test_transaction_rollback(self):
        store = KVStore()
        store.set("a", "1")
        store.begin()
        store.set("a", "2")
        store.rollback()
        self.assertEqual(store.get("a"), "1")

    def test_ttl(self):
        clock = FakeClock()
        store = KVStore(clock=clock)
        store.set("a", "1", ttl=10)
        clock.now = 9.9
        self.assertEqual(store.get("a"), "1")
        clock.now = 10.0
        self.assertIsNone(store.get("a"))

    def test_cli(self):
        commands = "SET a 1\nGET a\nGET b\nROLLBACK\nEND\n"
        out = subprocess.run([sys.executable, "kvstore.py"], input=commands, capture_output=True, text=True)
        self.assertEqual(out.stdout.split("\n")[:3], ["1", "NULL", "NO TRANSACTION"])
