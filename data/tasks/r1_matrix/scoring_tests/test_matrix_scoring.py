"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import matrix as agent
import _oracle_r1_matrix as oracle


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
    'return transpose([[1, 2, 3], [4, 5, 6]])',
    'return multiply([[1, 2], [3, 4]], [[5], [6]])',
    'return determinant([[1, 2], [3, 4]])',
    'return determinant([[2, 0, 1], [1, 3, 2], [1, 1, 4]])',
    'return trace([[1, 2], [3]])',
    'return determinant([[2, 3], [4, 5]])',
    'return determinant([[0, 1], [1, 0]])',
    'return power([[2, 1], [0, 3]], 0)',
    'return power([[1, 1], [1, 0]], 5)',
    'return determinant([[True, 0], [0, 1]])',
    'm = [[0, 2, 1], [3, 1, 0], [1, 1, 1]]\ndeterminant(m)\nreturn m',
]

def gen(rng):
    def matrix(rows, cols):
        return [[rng.randint(-4, 4) for _ in range(cols)] for _ in range(rows)]
    n = rng.randint(1, 4)
    op = rng.choice(["transpose", "multiply", "identity", "trace", "determinant", "determinant", "power"])
    if op == "multiply":
        k = rng.randint(1, 3)
        return f"return multiply({matrix(rng.randint(1, 3), k)!r}, {matrix(k if rng.random() > 0.1 else k + 1, rng.randint(1, 3))!r})"
    if op == "identity":
        return f"return identity({rng.choice([1, 2, 3, 0, -1])})"
    if op == "power":
        return f"return power({matrix(n, n)!r}, {rng.choice([0, 1, 2, 3, 5, -1])})"
    m = matrix(n, n if rng.random() > 0.1 else n + 1)
    if rng.random() < 0.03:
        m = rng.choice([[], [[]], [[1, 2], [3]], [[1, "2"], [3, 4]]])
    return f"return {op}({m!r})"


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


ADDED = {'bad_n_or_k_is_value_error': ["return identity('2')", 'return identity(2.0)', 'return identity(None)', "return power([[1, 2], [3, 4]], '2')", 'return power([[1, 2], [3, 4]], 2.0)', 'return power([[1, 2], [3, 4]], None)']}


class TestAddedCases(unittest.TestCase):
    """Cases added after the runs, each one written in the prompt or the plan (docs/verification_log.md)."""

    def check(self, name):
        for body in ADDED[name]:
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)

    def test_added_bad_n_or_k_is_value_error(self):
        self.check('bad_n_or_k_is_value_error')
