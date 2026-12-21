"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import rle as agent
import _oracle_s3_rle as oracle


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
    "return encode('aaabcc')",
    "return encode('5551')",
    "return decode('3ab2c')",
    "return decode('1a')",
    "return encode('\\\\\\\\x')",
    "return decode('12z')",
    "return decode('aa2a')",
    "return decode('ab3')",
    "return decode('\\\\a')",
    "return encode('\\u0663\\u0663')",
]

def gen(rng):
    if rng.random() < 0.55:
        alphabet = rng.choice(["ab", "a1", "\\x9", "zé0 ", "\u0663a5"])
        text = "".join(rng.choice(alphabet) * rng.choice([1, 1, 2, 3, 12]) for _ in range(rng.randint(0, 6)))
        return rng.choice([f"return encode({text!r})", f"return decode(encode({text!r}))"])
    pieces = ["a", "b", "2a", "10b", "\\1", "\\\\", "3\\0", "1a", "0a", "02a", "\\", "\\q", "9", " ", "\u0663"]
    code = "".join(rng.choice(pieces) for _ in range(rng.randint(0, 5)))
    if rng.random() < 0.03:
        return "return encode(None)"
    return f"return decode({code!r})"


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
