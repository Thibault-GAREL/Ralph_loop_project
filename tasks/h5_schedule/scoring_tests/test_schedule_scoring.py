"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import schedule as agent
import _oracle_h5_schedule as oracle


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
    "return conflicts([{'name': 'a', 'room': 1, 'start': 0, 'end': 60}, {'name': 'b', 'room': 1, 'start': 30, 'end': 90}])",
    "return conflicts([{'name': 'b', 'room': 1, 'start': 0, 'end': 60, 'people': ['zoe']}, {'name': 'a', 'room': 2, 'start': 59, 'end': 90, 'people': ['zoe']}])",
    "return conflicts([{'name': 'a', 'room': 1, 'start': 0, 'end': 60, 'people': ['x']}, {'name': 'b', 'room': 2, 'start': 70, 'end': 90, 'people': ['x']}])",
    "return conflicts([{'name': 'a', 'room': 1, 'start': 10, 'end': 10}, {'name': 'b', 'room': 1, 'start': 0, 'end': 5}])",
    "return conflicts([{'name': 'a', 'room': 1, 'start': 0, 'end': 60}, {'name': 'b', 'room': 1, 'start': 60, 'end': 90}])",
    "return conflicts([{'name': 'a', 'room': 1, 'start': 0, 'end': 60, 'people': ['x']}, {'name': 'b', 'room': 2, 'start': 75, 'end': 90, 'people': ['x']}])",
    "return conflicts([{'name': 'a', 'room': 1, 'start': 5, 'end': 1}])",
    "return conflicts([{'name': 'a', 'room': 1, 'start': 0, 'end': 60}, {'name': 'b', 'room': 2, 'start': 0, 'end': 60}])",
]

def gen(rng):
    events = []
    for k in range(rng.randint(0, 5)):
        start = rng.choice([0, 30, 55, 60, 70, 74, 75, 90, 120])
        event = {"name": rng.choice("abcdef") + str(k), "room": rng.choice([1, 2, 3]), "start": start,
                 "end": start + rng.choice([10, 30, 60]) if rng.random() > 0.04 else start}
        if rng.random() < 0.6:
            event["people"] = rng.sample(["x", "y", "z"], rng.randint(0, 2))
        events.append(event)
    return f"return conflicts({events!r})"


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
        cls.source = Path("schedule.py").read_text(encoding="utf-8")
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
        for token in ['15']:
            self.assertLessEqual(self.source.count(token), 1, msg=token)
