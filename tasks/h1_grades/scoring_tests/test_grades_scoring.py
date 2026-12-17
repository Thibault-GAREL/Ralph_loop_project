"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import grades as agent
import _oracle_h1_grades as oracle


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
    "return report([{'name': 'ana', 'marks': [15, 17, 16]}, {'name': 'bo', 'marks': [8, 9, 7]}])",
    "return report([{'name': 'cy', 'marks': [20, 20, 20], 'bonus': True}])",
    "return report([{'name': 'di', 'marks': [12]}])",
    "return report([{'name': 'ed', 'marks': [21]}])",
    "return report([{'name': 'f', 'marks': [2, 3, 4]}, {'name': 'g', 'marks': [10, 10, 10]}])",
    "return report([{'name': 'h', 'marks': []}])",
    "return report([{'marks': [10]}])",
    'return report(None)',
]

def gen(rng):
    students = []
    for k in range(rng.randint(0, 5)):
        student = {"name": f"s{k}", "marks": [rng.choice([0, 7, 9.5, 10, 11.75, 12, 13.99, 14, 15.5, 16, 19, 20])
                                               for _ in range(rng.randint(0, 5))]}
        if rng.random() < 0.3:
            student["bonus"] = rng.choice([True, False, 1, 0])
        if rng.random() < 0.03:
            student = rng.choice([{"name": "x"}, {"name": "y", "marks": [25]}, {"name": "z", "marks": [-1]}])
        students.append(student)
    return f"return report({students!r})"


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
        cls.source = Path("grades.py").read_text(encoding="utf-8")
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
        for token in ['0.5', '16', '14', '12']:
            self.assertLessEqual(self.source.count(token), 1, msg=token)
