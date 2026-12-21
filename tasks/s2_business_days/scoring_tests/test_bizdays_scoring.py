"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import bizdays as agent
import _oracle_s2_business_days as oracle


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
    "return add_business_days('2026-12-18', 1)",
    "return add_business_days('2026-12-24', 1, holidays=('2026-12-25',))",
    "return business_days_between('2026-12-14', '2026-12-21')",
    "return add_business_days('2026-02-30', 1)",
    "return add_business_days('2026-12-19', 0)",
    "return add_business_days('2026-12-21', -1)",
    "return business_days_between('2026-12-21', '2026-12-14')",
    "return add_business_days('2026-12-18', True)",
    "return add_business_days('2026-12-18', 1, holidays=('2026/12/25',))",
    "return business_days_between('20261214', '2026-12-21')",
]

def gen(rng):
    import datetime

    def day():
        if rng.random() < 0.05:
            return rng.choice(["2026-13-01", "2026-1-05", "26-01-05", "2026-01-05 ", "2027-02-29", "2026-W51-1"])
        d = datetime.date(2026, 12, 1) + datetime.timedelta(days=rng.randrange(-40, 60))
        return d.isoformat()

    holidays = tuple(day() for _ in range(rng.choice([0, 0, 1, 2, 4])))
    if rng.random() < 0.5:
        n = rng.choice([0, 0, 1, -1, 2, 5, -5, 9, -12, 23]) if rng.random() > 0.03 else rng.choice(["True", "1.0", "'2'"])
        return f"return add_business_days({day()!r}, {n}, holidays={holidays!r})"
    return f"return business_days_between({day()!r}, {day()!r}, holidays={holidays!r})"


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
