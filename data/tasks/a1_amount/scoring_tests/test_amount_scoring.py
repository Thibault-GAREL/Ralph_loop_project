"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import amount as agent
import _oracle_a1_amount as oracle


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
    "return parse_amount('12')",
    "return parse_amount('12,5')",
    "return parse_amount('1 234.56 €')",
    "return parse_amount('1.234,56')",
    "return parse_amount('1,234')",
    "return parse_amount('EUR -7.05')",
    "return parse_amount('(12,00)')",
    "return parse_amount('1.2345')",
    "return parse_amount('12,5.30')",
    "return parse_amount('0,5')",
    "return parse_amount('1 000')",
    "return parse_amount('12.3.4')",
    "return parse_amount('(5 €)')",
    "return parse_amount('abc')",
]

def gen(rng):
    def integer():
        value = rng.choice([0, 7, 12, 305, 1234, 98765, 1000000, 4321987])
        style = rng.choice(["plain", "plain", "space", "comma", "point"])
        digits = str(value)
        if style == "plain" or value < 1000:
            return digits, None
        groups = []
        while digits:
            groups.insert(0, digits[-3:])
            digits = digits[:-3]
        sep = {"space": " ", "comma": ",", "point": "."}[style]
        return sep.join(groups), sep

    body, thousands = integer()
    if rng.random() < 0.6:
        decimal_mark = rng.choice([",", "."])
        if thousands == decimal_mark:
            decimal_mark = "." if decimal_mark == "," else ","
        decimals = rng.choice(["5", "50", "05", "99", "1234", "123"] if rng.random() < 0.1 else ["5", "50", "05", "99"])
        body += decimal_mark + decimals
    sign = rng.choice(["", "", "", "-", "paren"])
    currency = rng.choice(["", "", "€", "EUR", "$", "usd"])
    position = rng.choice(["before", "after"])
    text = ("-" if sign == "-" else "") + body
    if currency:
        text = (currency + rng.choice(["", " "]) + text) if position == "before" else (text + rng.choice(["", " "]) + currency)
    if sign == "paren":
        text = "(" + text + ")"
    if rng.random() < 0.05:
        text = rng.choice(["", " ", "1..2", "12,", "1  234", "1,2,3", "--5", "12 apples"])
    return f"return parse_amount({text!r})"


def unshown(body):
    return "$" in body or "usd" in body.lower()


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
