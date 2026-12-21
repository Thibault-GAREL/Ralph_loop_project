"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import intervals as agent
import _oracle_r5_intervals as oracle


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
    'return merge([(5, 8), (1, 4), (3, 6)])',
    'return merge([(1, 3), (3, 5)])',
    'return total_length([(0, 10), (5, 15), (20, 21)])',
    'return subtract([(0, 10)], [(2, 4), (6, 7)])',
    'return merge([(5, 8), (2, 5)])',
    'return total_length([(0, 2), (2, 4)])',
    'return intersect([(0, 5), (10, 15)], [(3, 12)])',
    'return merge([(3, 3)])',
    'return subtract([(1, 4)], [(0, 9)])',
    'return intersect([], [(1, 2)])',
]

def gen(rng):
    def intervals():
        out = []
        for _ in range(rng.randint(0, 4)):
            start = rng.randint(0, 20)
            out.append((start, start + rng.choice([1, 2, 3, 5, 8])))
        if rng.random() < 0.04:
            out.append(rng.choice([(4, 4), (5, 2), (1,), (1, 2.5), (True, 3)]))
        return out
    fn = rng.choice(["merge", "total_length", "intersect", "subtract"])
    if fn in ("merge", "total_length"):
        return f"return {fn}({intervals()!r})"
    return f"return {fn}({intervals()!r}, {intervals()!r})"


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
