"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import slug as agent
import _oracle_a2_slug as oracle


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
    "return slugify('Hello, World!')",
    "return slugify('Crème Brûlée à Paris')",
    "return slugify('Tom & Jerry')",
    "return slugify('L\\'été de l’an 2000')",
    "return slugify('!!!')",
    "return slugify('The quick brown fox jumps over the lazy dog again and again')",
    "return slugify('x' * 45)",
    "return slugify('  --Déjà vu--  ')",
    "return slugify('C++ & C#')",
    'return slugify("Rock\'n\'Roll")',
    "return slugify('Ça marche à 100 %')",
    "return slugify('aaaaaaaaaa bbbbbbbbbb cccccccccc ddddddddd and more')",
    "return slugify('')",
]

def gen(rng):
    words = ["Hello", "WORLD", "été", "Crème", "à", "Ça", "naïve", "café", "2026", "C++", "Tom", "&",
             "l'été", "l’an", "rock'n'roll", "!!!", "--", "a", "supercalifragilisticexpialidocious", "%", "x" * 42]
    title = rng.choice([" ", "  ", " - ", ", ", "_"]).join(rng.choice(words) for _ in range(rng.randint(0, 9)))
    if rng.random() < 0.2:
        title = rng.choice(["  ", "--", "!"]) + title + rng.choice(["  ", "--", "?"])
    return f"return slugify({title!r})"


def unshown(body):
    import re
    title = eval(re.fullmatch(r"return slugify\((.*)\)", body).group(1))
    words = [w for w in re.split(r"[ ,_-]+", title) if re.search(r"[^\W_]|&", w)]
    return any(len(w) > 40 for w in words[1:]) and len(words[0]) <= 40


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
