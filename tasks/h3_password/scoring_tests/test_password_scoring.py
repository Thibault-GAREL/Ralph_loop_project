"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import password as agent
import _oracle_h3_password as oracle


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
    "return check('aaapassword')",
    "return check('Correct-Horse1')",
    "return check('Correct-Horse-Battery-9')",
    "return check('Bob-Builder-2026', user='bob')",
    "return check('Ab1-' * 17)",
    "return check('Abcdefghijk1')",
    "return check('abcdefghijkl1')",
    'return check(12345678901234)',
]

def gen(rng):
    pieces = ["a", "B", "7", "-", "é", "É", "٣", "aaa", "password", "QWERTY", "bob", "x" * 10, "Zz9!", " "]
    pw = "".join(rng.choice(pieces) for _ in range(rng.randint(0, 9)))
    user = rng.choice([None, None, "bob", "", "BOB", "x"])
    if rng.random() < 0.02:
        return "return check(None)"
    return f"return check({pw!r}, user={user!r})"


class TestAgainstOracle(unittest.TestCase):
    def test_fixed_scenarios(self):
        for body in FIXED:
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)

    def test_random_scenarios(self):
        rng = random.Random(1234)
        for _ in range(400):
            body = gen(rng)
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)


import ast
from pathlib import Path


class TestStructureProxy(unittest.TestCase):
    """Proxy of readability only: the blind human rating stays the reference."""

    @classmethod
    def setUpClass(cls):
        cls.source = Path("password.py").read_text(encoding="utf-8")
        cls.functions = [n for n in ast.walk(ast.parse(cls.source))
                         if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]

    def test_split_into_functions(self):
        self.assertGreaterEqual(len(self.functions), 4)

    def test_short_functions(self):
        for f in self.functions:
            self.assertLessEqual(f.end_lineno - f.lineno + 1, 25, msg=f.name)

    def test_docstrings(self):
        for f in self.functions:
            self.assertIsNotNone(ast.get_docstring(f), msg=f.name)

    def test_shallow_nesting(self):
        blocks = (ast.If, ast.For, ast.While, ast.With, ast.Try)

        def depth(node, level=0):
            inner = [depth(c, level + isinstance(c, blocks)) for c in ast.iter_child_nodes(node)]
            return max([level, *inner])

        for f in self.functions:
            self.assertLessEqual(depth(f), 3, msg=f.name)

    def test_magic_values_written_once(self):
        for token in ['64', 'qwerty']:
            self.assertLessEqual(self.source.count(token), 1, msg=token)
