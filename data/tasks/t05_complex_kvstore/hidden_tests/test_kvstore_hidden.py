import subprocess
import sys
import unittest

from kvstore import KVStore


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


class TestKVStoreHidden(unittest.TestCase):
    def test_nested_commit_then_outer_rollback(self):
        store = KVStore()
        store.begin()
        store.set("a", "1")
        store.begin()
        store.set("a", "2")
        store.commit()
        self.assertEqual(store.get("a"), "2")
        store.rollback()
        self.assertIsNone(store.get("a"))

    def test_count(self):
        store = KVStore()
        store.set("a", "x")
        store.set("b", "x")
        store.begin()
        store.delete("a")
        self.assertEqual(store.count("x"), 1)
        store.rollback()
        self.assertEqual(store.count("x"), 2)

    def test_expired_delete(self):
        clock = FakeClock()
        store = KVStore(clock=clock)
        store.set("a", "1", ttl=1)
        clock.now = 2
        self.assertFalse(store.delete("a"))

    def test_cli_count_and_commit(self):
        commands = "BEGIN\nSET a x\nSET b x\nCOMMIT\nCOUNT x\nCOMMIT\n"
        out = subprocess.run([sys.executable, "kvstore.py"], input=commands, capture_output=True, text=True)
        self.assertEqual(out.stdout.split("\n")[:2], ["2", "NO TRANSACTION"])
