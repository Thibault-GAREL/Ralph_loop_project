"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import lru as agent
import _oracle_c5_cache as oracle


def T(fn, *args, **kwargs):
    try:
        return ("ok", fn(*args, **kwargs))
    except Exception as error:
        return ("err", type(error).__name__)


def norm(value):
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, (list, tuple)):
        return type(value)(norm(v) for v in value)
    if isinstance(value, dict):
        return {k: norm(v) for k, v in value.items()}
    return value


def run(body, module):
    namespace = {k: v for k, v in vars(module).items() if not k.startswith("__")}
    namespace["T"] = T
    exec("def _scenario():\n" + textwrap.indent(textwrap.dedent(body).strip(), "    "), namespace)
    return norm(T(namespace["_scenario"]))


FIXED = [
    "c = Cache(2)\nc.put('a', 1)\nc.put('b', 2)\nc.get('a')\nc.put('c', 3)\nreturn [c.keys(), c.stats()]",
    "now = [0.0]\nc = Cache(3, clock=lambda: now[0])\nc.put('a', 1, ttl=5)\nnow[0] = 5.0\nreturn [c.get('a', 'gone'), c.stats()]",
    "c = Cache(2)\nc.put('a', 1)\nc.put('b', 2)\nc.peek('a')\nc.put('c', 3)\nreturn c.keys()",
    'Cache(0)',
    "now = [0.0]\nc = Cache(2, clock=lambda: now[0])\nc.put('a', 1, ttl=1)\nc.put('b', 2)\nnow[0] = 2.0\nc.put('c', 3)\nreturn [c.keys(), c.stats()]",
    "c = Cache(2)\nc.put('a', 1)\nc.put('b', 2)\nc.put('a', 10)\nc.put('c', 3)\nreturn [c.keys(), c.peek('a')]",
    "now = [0.0]\nc = Cache(2, clock=lambda: now[0])\nc.put('a', 1, ttl=1)\nnow[0] = 3.0\nreturn [len(c), c.stats(), c.delete('a'), c.stats()]",
    "c = Cache(3)\nfor k in 'abc':\n    c.put(k, k)\nc.resize(1)\nreturn [c.keys(), c.stats()]",
    "Cache(1).put('a', 1, ttl=True)",
    "c = Cache(1)\nreturn [c.get('x'), c.get('x', 0), c.stats()]",
]

def gen(rng):
    lines = ["now = [0.0]", f"c = Cache({rng.choice([1, 2, 3])}, clock=lambda: now[0])", "out = []"]
    for _ in range(rng.randint(1, 15)):
        op = rng.choice(["put", "put", "put", "get", "get", "peek", "delete", "keys", "len", "resize", "tick", "stats"])
        key = rng.choice("abcd")
        if op == "put":
            ttl = rng.choice([None, None, 1, 2, 2.5, 5, 0, -1, "True"])
            call = f"c.put, {key!r}, {rng.randint(0, 9)}, {ttl}"
        elif op in ("get", "peek", "delete"):
            call = f"c.{op}, {key!r}"
        elif op == "keys":
            call = "c.keys"
        elif op == "len":
            call = "len, c"
        elif op == "resize":
            call = f"c.resize, {rng.choice([1, 2, 3, 4, 0])}"
        elif op == "stats":
            call = "c.stats"
        else:
            lines.append(f"now[0] += {rng.choice([0.5, 1, 1, 2, 3])}")
            continue
        lines.append(f"out.append(T({call}))")
    lines.append("out.append([c.keys(), c.stats()])")
    lines.append("return out")
    return "\n".join(lines)


def unshown(body):
    return False


class TestAgainstOracle(unittest.TestCase):
    def test_fixed_scenarios(self):
        for body in FIXED:
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)

    def test_random_scenarios(self):
        rng = random.Random(1234)
        for _ in range(400):
            body = gen(rng)
            if unshown(body):  # convention never shown to the agent
                continue
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)
