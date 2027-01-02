"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import phone as agent
import _oracle_a4_phone as oracle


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
    "return normalize_phone('06 12 34 56 78')",
    "return normalize_phone('+33 (0)6 12 34 56 78')",
    "return normalize_phone('0033 6.12.34.56.78')",
    "return normalize_phone('+44 20 7946 0958')",
    "return normalize_phone('00 1 212-555-0100')",
    "return normalize_phone('06 12 34 56')",
    "return normalize_phone('06-12-34-56-7a')",
    "return normalize_phone('(06) 12 34 56 78')",
    "return normalize_phone('612345678')",
    "return normalize_phone('01.23.45.67.89')",
    "return normalize_phone('+33 6 12 34 56 7')",
    "return normalize_phone('+33 1 23 45 67 89')",
    "return normalize_phone('+49 30 1234567')",
    "return normalize_phone('00 41 44 668 18 00')",
    "return normalize_phone('+1 212 555 0100')",
]

def gen(rng):
    nine = rng.choice("123456789") + "".join(rng.choice("0123456789") for _ in range(8))
    groups = lambda d, size: rng.choice([" ", ".", "-", ""]).join(d[i:i + size] for i in range(0, len(d), size))
    kind = rng.choice(["national", "plus", "double", "zero_paren", "foreign", "foreign00", "junk"])
    if kind == "national":
        text = groups("0" + nine, 2)
    elif kind == "plus":
        text = "+33 " + groups(nine, rng.choice([2, 3]))
    elif kind == "double":
        text = "0033 " + groups(nine, 2)
    elif kind == "zero_paren":
        text = rng.choice(["+33 (0)", "0033 (0)"]) + groups(nine, 2)
    elif kind in ("foreign", "foreign00"):
        country = rng.choice(["44", "49", "1", "41", "39"])
        rest = "".join(rng.choice("0123456789") for _ in range(rng.choice([8, 9, 10])))
        text = ("+" if kind == "foreign" else "00") + country + " " + groups(rest, 3)
    else:
        text = rng.choice(["", "06 12", "06 12 34 56 78 9", "+33 1 23 45 67", "0612x45678", "(01) 23 45 67 89",
                           "00", "+", "6 12 34 56 78"])
    return f"return normalize_phone({text!r})"


def unshown(body):
    import re
    return re.search(r"'(\+|00)(44|49|1|41|39) 0", body) is not None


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
