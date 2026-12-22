"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import textstats as agent
import _oracle_r4_textstats as oracle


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
    'return word_count("Don\'t panic, it\'s only rock\'n\'roll.")',
    "return sentence_count('Wait... what?! Really.')",
    "return average_word_length('The cat sat on the mat')",
    "return top_words('b a b a c', 2)",
    'return word_count("\'quoted\' words")',
    "return sentence_count('One. Two three')",
    "return top_words('z y z y x', 1)",
    "return top_words('Hello hello world', 5)",
    "return top_words('a', -1)",
    "return average_word_length('...')",
]

def gen(rng):
    vocab = ["a", "b", "z", "Cat", "cat", "don't", "rock'n'roll", "'quoted'", "naïve", "42", "x_y", "end"]
    text = ""
    for _ in range(rng.randint(0, 12)):
        text += rng.choice(vocab) + rng.choice([" ", " ", ", ", ". ", "! ", "?! ", "... ", "\n"])
    fn = rng.choice(["word_count", "sentence_count", "average_word_length", "top_words", "top_words"])
    if fn == "top_words":
        return f"return top_words({text!r}, {rng.choice([0, 1, 2, 3, 10, -1])})"
    return f"return {fn}({text!r})"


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
