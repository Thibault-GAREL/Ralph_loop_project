"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import humanize as agent
import _oracle_r2_humanize as oracle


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
    'return humanize(3)',
    'return humanize(42)',
    'return humanize(60)',
    'return humanize(-7200)',
    'return humanize(90000)',
    'return humanize(119)',
    'return humanize(3600)',
    'return humanize(-86400)',
    'return humanize(40 * 86400)',
    'return humanize(-400 * 86400)',
    'return humanize(True)',
]

def gen(rng):
    size = rng.choice([0, 9, 10, 59, 60, 61, 119, 120, 3599, 3600, 7199, 86399, 86400, 172799, 172800,
                       2591999, 2592000, 5184000, 31535999, 31536000, 63072000])
    size += rng.choice([0, 0, rng.randint(0, 999)])
    delta = size * rng.choice([1, -1])
    if rng.random() < 0.03:
        return f"return humanize({rng.choice(['1.5', 'None', 'False', repr('60')])})"
    return f"return humanize({delta})"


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
