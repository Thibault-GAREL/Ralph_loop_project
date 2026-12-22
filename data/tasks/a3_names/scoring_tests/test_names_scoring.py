"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import names as agent
import _oracle_a3_names as oracle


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
    "return format_name('  jean-PIERRE   dupont ')",
    "return format_name('ludwig VAN beethoven')",
    "return format_name('van halen')",
    "return format_name('DE GAULLE, charles')",
    'return format_name("shaquille o\'neal")',
    "return format_name('ronald mcdonald')",
    "return format_name('   ')",
    "return format_name('john smith3')",
    "return format_name('ÉLODIE de la FONTAINE')",
    "return format_name('MCDONALD, ronald-james')",
    "return format_name('a, b, c')",
    "return format_name('jean--luc')",
    'return format_name("d\'artagnan")',
    "return format_name('LE PEN, marine')",
]

def gen(rng):
    firsts = ["jean", "MARIE", "élodie", "jean-pierre", "ANNE-sophie", "o'brien", "Ludwig", "x"]
    lasts = ["dupont", "MCDONALD", "o'neal", "van", "der", "de", "LA", "fontaine", "beethoven", "smith-jones", "le"]
    words = [rng.choice(firsts)] + [rng.choice(lasts) for _ in range(rng.randint(1, 3))]
    if rng.random() < 0.3:
        text = " ".join(words[1:]).upper() + rng.choice([", ", ",", " , "]) + words[0]
    else:
        text = rng.choice([" ", "  ", "\t"]).join(words)
    if rng.random() < 0.08:
        text = rng.choice(["", "   ", "jean--luc", "a,b,c", "r2d2", "-x", "anne-", ","])
    return f"return format_name({text!r})"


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
