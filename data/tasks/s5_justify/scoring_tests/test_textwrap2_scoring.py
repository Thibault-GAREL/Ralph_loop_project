"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import textwrap2 as agent
import _oracle_s5_justify as oracle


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
    "return wrap('the quick brown fox jumps over the lazy dog', 10)",
    "return justify('the quick brown fox jumps over the lazy dog', 16)",
    "return wrap('one two\\n\\n\\nthree', 20)",
    "return wrap('abc', 0)",
    "return wrap('ab abcdefghij cd', 4)",
    "return wrap('x abcdefgh y', 4)",
    "return justify('a b c d e f', 8)",
    "return justify('aa bb cc dd\\n   \\nee', 5)",
    "return wrap('  \\n \\t ', 5)",
    "return wrap('a', True)",
]

def gen(rng):
    words = ["a", "to", "the", "word", "longer", "abcdefghijk", "x" * 23, "mid"]
    paragraphs = []
    for _ in range(rng.randint(0, 3)):
        lines = [rng.choice([" ", "  ", "\t"]).join(rng.choice(words) for _ in range(rng.randint(1, 8)))
                 for _ in range(rng.randint(1, 3))]
        paragraphs.append("\n".join(lines))
    text = rng.choice(["\n\n", "\n \n", "\n\t\n\n"]).join(paragraphs)
    if rng.random() < 0.3:
        text = rng.choice(["", "\n", " "]) + text + rng.choice(["", "\n\n", " "])
    width = rng.choice([1, 2, 3, 5, 7, 10, 12, 16, 25]) if rng.random() > 0.03 else rng.choice([0, -1, "'5'"])
    return f"return {rng.choice(['wrap', 'justify'])}({text!r}, {width})"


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
