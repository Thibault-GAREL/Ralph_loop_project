"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import checkout as agent
import _oracle_r3_checkout as oracle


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
    "return checkout([('pen', 250, 4)])",
    "return checkout([('cup', 1265, 10)])",
    "return checkout([('book', 2399, 3)], coupon='SAVE5')",
    "return checkout([('mug', 1500, 2)])",
    "return checkout([('a', 1000, 3)])",
    "return checkout([('a', 4999, 1)], coupon='FLAT10')",
    "return checkout([('a', 550, 10)], coupon='FLAT10')",
    "return checkout([('a', 100, 1)], coupon='save5')",
    "return checkout([('a', 100, 0)])",
    'return checkout([])',
    "return checkout([('x', 600, 5)])",
    "return checkout([('x', 3158, 1)], coupon='SAVE5')",
]

def gen(rng):
    items = [(rng.choice(["a", "b", "c"]), rng.choice([0, 99, 250, 600, 1000, 1265, 1500, 2399, 4999]),
              rng.choice([1, 1, 2, 3, 9, 10, 11, 25])) for _ in range(rng.randint(0, 4))]
    if rng.random() < 0.04:
        items.append(rng.choice([("", 1, 1), ("a", -1, 1), ("a", 1, 0), ("a", 1.5, 1), ("a", 1)]))
    coupon = rng.choice([None, None, "SAVE5", "FLAT10", "SAVE5", "bad"] if rng.random() > 0.05 else ["save5"])
    return f"return checkout({items!r}, coupon={coupon!r})"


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
