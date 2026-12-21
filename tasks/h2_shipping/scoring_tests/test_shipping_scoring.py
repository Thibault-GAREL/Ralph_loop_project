"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import shipping as agent
import _oracle_h2_shipping as oracle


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
    "return quote({'weight': 2})",
    "return quote({'weight': 0.5, 'dest': 'DE', 'express': True})",
    "return quote({'weight': 1, 'insured': True, 'value': 1000})",
    "return quote({'weight': 21})",
    "return quote({'weight': 25, 'dest': 'US'})",
    "return quote({'weight': 3, 'insured': True})",
    "return quote({'weight': 20, 'dest': 'IT', 'express': 1, 'insured': 1, 'value': 99999, 'fragile': 1})",
    "return quote({'weight': 0})",
]

def gen(rng):
    parcel = {"weight": rng.choice([0.1, 1, 1.01, 3, 5, 5.5, 20, 20.5, 0, -1])}
    if rng.random() < 0.8:
        parcel["dest"] = rng.choice(["FR", "BE", "DE", "ES", "IT", "US", "fr"])
    for option in ("express", "insured", "fragile"):
        if rng.random() < 0.4:
            parcel[option] = rng.choice([True, False, 1])
    if rng.random() < 0.5:
        parcel["value"] = rng.choice([0, 1, 4999, 5000, 5049, 12345, -10])
    if rng.random() < 0.02:
        parcel = rng.choice([None, {}, {"dest": "FR"}])
    return f"return quote({parcel!r})"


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
