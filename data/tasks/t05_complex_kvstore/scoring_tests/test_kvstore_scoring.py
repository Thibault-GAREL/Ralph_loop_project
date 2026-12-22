import random
import subprocess
import sys
import unittest

from kvstore import KVStore


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


class Model:
    """Straightforward model of the specification: a stack of full copies."""

    def __init__(self, clock):
        self.clock = clock
        self.data = {}
        self.stack = []

    def _live(self):
        return {k: v for k, (v, exp) in self.data.items() if exp is None or self.clock() < exp}

    def set(self, key, value, ttl=None):
        self.data[key] = (value, None if ttl is None else self.clock() + ttl)

    def get(self, key):
        return self._live().get(key)

    def delete(self, key):
        if key in self._live():
            self.data.pop(key)
            return True
        return False

    def count(self, value):
        return sum(1 for v in self._live().values() if v == value)

    def begin(self):
        self.stack.append(dict(self.data))

    def rollback(self):
        if not self.stack:
            raise RuntimeError
        self.data = self.stack.pop()

    def commit(self):
        if not self.stack:
            raise RuntimeError
        self.stack.pop()


def call(target, name, *args):
    try:
        return ("ok", getattr(target, name)(*args))
    except RuntimeError:
        return ("RuntimeError",)


class TestAgainstModel(unittest.TestCase):
    def test_random_sequences(self):
        rng = random.Random(7)
        for _ in range(400):
            clock = FakeClock()
            store, model = KVStore(clock=clock), Model(clock)
            for _ in range(rng.randint(5, 40)):
                op = rng.choice(["set", "set", "set_ttl", "get", "delete", "count", "begin", "rollback", "commit", "tick"])
                key, value = rng.choice("abc"), rng.choice("xyz")
                if op == "tick":
                    clock.now += rng.choice([0.5, 1, 3])
                    continue
                args = {"set": (key, value), "set_ttl": (key, value, rng.choice([1, 2, 5])), "get": (key,),
                        "delete": (key,), "count": (value,)}.get(op, ())
                name = "set" if op == "set_ttl" else op
                self.assertEqual(call(store, name, *args), call(model, name, *args))


class TestEdgeCases(unittest.TestCase):
    def test_rollback_restores_expiry(self):
        clock = FakeClock()
        store = KVStore(clock=clock)
        store.set("a", "1", ttl=5)
        store.begin()
        store.set("a", "2")
        store.rollback()
        clock.now = 6
        self.assertIsNone(store.get("a"))

    def test_set_replaces_expiry(self):
        clock = FakeClock()
        store = KVStore(clock=clock)
        store.set("a", "1", ttl=1)
        store.set("a", "2")
        clock.now = 100
        self.assertEqual(store.get("a"), "2")

    def test_commit_without_transaction(self):
        with self.assertRaises(RuntimeError):
            KVStore().commit()

    def test_cli_full(self):
        commands = "\n".join([
            "SET a 10", "SET b 10", "COUNT 10", "BEGIN", "DELETE a", "COUNT 10", "BEGIN", "SET c 10",
            "COMMIT", "COUNT 10", "ROLLBACK", "COUNT 10", "GET c", "COMMIT", "SET t v 0", "GET t", "END", "GET a",
        ]) + "\n"
        out = subprocess.run([sys.executable, "kvstore.py"], input=commands, capture_output=True, text=True)
        self.assertEqual(out.stdout.splitlines(), ["2", "1", "2", "2", "NULL", "NO TRANSACTION", "NULL"])

    def test_cli_end_of_input(self):
        out = subprocess.run([sys.executable, "kvstore.py"], input="SET a 1\nGET a", capture_output=True,
                             text=True, timeout=10)
        self.assertEqual(out.stdout.splitlines(), ["1"])
