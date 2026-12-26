"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import money as agent
import _oracle_r6_money as oracle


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
    "return round_half_even('1.0051', 2)",
    "return round_half_even('2.5', 0)",
    'return split_bill(100, 3)',
    'return format_money(123456)',
    "return round_half_even('3.5', 0)",
    "return round_half_even('-2.5', 0)",
    "return round_half_even('1.2', 3)",
    "return convert(1000, '1.0825')",
    'return split_bill(5, 0)',
    'return format_money(-5)',
]

def gen(rng):
    fn = rng.choice(["round_half_even", "round_half_even", "split_bill", "format_money", "convert"])
    if fn == "round_half_even":
        value = rng.choice(["", "-"]) + str(rng.randint(0, 999)) + rng.choice(["", "." + "".join(rng.choice("0123456789") for _ in range(rng.randint(1, 4))), ".5", ".25", ".125", ".005"])
        if rng.random() < 0.04:
            value = rng.choice(["1e3", "+1", "1.", ".5", "--1", "", "١٢"])
        return f"return round_half_even({value!r}, {rng.choice([0, 0, 1, 2, 2, 3, -1])})"
    if fn == "split_bill":
        return f"return split_bill({rng.choice([0, 1, 7, 100, 101, 9999, -1])}, {rng.choice([1, 2, 3, 4, 7, 0])})"
    if fn == "format_money":
        return f"return format_money({rng.choice([0, 5, -5, 99, 100, 123456, -1000000, 100000000, rng.randint(-10**9, 10**9)])})"
    rate = rng.choice(["1", "0.5", "1.0825", "0.9137", "2.25", "0", "-1", "1.5e2"])
    return f"return convert({rng.choice([0, 1, 3, 1000, 12345, -250])}, {rate!r})"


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


ADDED = {'exact_beyond_28_digits': ["return round_half_even('1', 30)", "return round_half_even('-0.5', 40)", "return round_half_even('1234567890123456789012345678901234.565', 2)", "return convert(10**30, '1')", "return convert(10**30, '0.5')", "return convert(1234567890123456789012345678901, '1.0825')"]}


class TestAddedCases(unittest.TestCase):
    """Cases added after the runs, each one written in the prompt or the plan (docs/verification_log.md)."""

    def check(self, name):
        for body in ADDED[name]:
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)

    def test_added_exact_beyond_28_digits(self):
        self.check('exact_beyond_28_digits')
