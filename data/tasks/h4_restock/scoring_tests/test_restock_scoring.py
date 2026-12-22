"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import restock as agent
import _oracle_h4_restock as oracle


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
    "return plan({'a': 2, 'b': 30}, {'a': [3, 3, 3], 'b': [4, 4]})",
    "return plan({'a': 100}, {'a': [1, 2]})",
    "return plan({'a': 0}, {'a': [0.1]}, lead=2)",
    'return plan({}, {}, lead=0)',
    "return plan({'a': 10}, {'a': [100] * 10 + [1] * 28})",
    "return plan({'a': 0}, {})",
    "return plan({'a': -1}, {'a': [1]})",
    "return plan({'a': 1}, {'a': [1.3]}, lead=5)",
]

def gen(rng):
    skus = rng.sample(["p", "q", "r", "s", "t"], rng.randint(0, 4))
    stock = {k: rng.choice([0, 1, 4, 10, 25, 60, 200]) for k in skus}
    sales = {k: [rng.choice([0, 0.5, 1, 2, 3.3, 7, 12]) for _ in range(rng.choice([0, 1, 5, 28, 35]))]
             for k in skus if rng.random() < 0.85}
    lead = rng.choice([1, 2, 7, 7, 14]) if rng.random() > 0.03 else 0
    if rng.random() < 0.02:
        stock["z"] = -3
    return f"return plan({stock!r}, {sales!r}, lead={lead})"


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
