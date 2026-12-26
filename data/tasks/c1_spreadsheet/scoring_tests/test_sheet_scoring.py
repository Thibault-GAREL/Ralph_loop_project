"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import sheet as agent
import _oracle_c1_spreadsheet as oracle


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
    "s = Sheet()\ns.set('A1', '2')\ns.set('B1', '=A1 + 3 * 4')\nreturn s.get('B1')",
    "s = Sheet()\nfor k, v in enumerate(['1', '2', '3.5'], 1):\n    s.set(f'A{k}', v)\ns.set('B1', '=SUM(A1:A3)')\nreturn s.get('B1')",
    "s = Sheet()\ns.set('A1', '=1 / (B1 - B1)')\nreturn s.get('A1')",
    "s = Sheet()\ns.set('A1', '=B1 + 1')\ns.set('B1', '=A1')\nreturn [s.get('A1'), s.get('B1')]",
    "s = Sheet()\ns.set('A1', '=2 + * 3')",
    "return Sheet().get('C9')",
    "s = Sheet()\ns.set('A1', '4')\ns.set('A3', '8')\ns.set('B1', '=AVG(A1:A3)')\nreturn s.get('B1')",
    "s = Sheet()\ns.set('A1', '=1/0')\ns.set('B1', '=A1 + 1')\nreturn s.get('B1')",
    "s = Sheet()\ns.set('A1', '=A1')\ns.set('B1', '=A1 * 2')\nreturn s.get('B1')",
    "s = Sheet()\ns.set('A1', '1')\ns.set('B1', '=a1*10')\ns.set('A1', '2')\nreturn s.get('b1')",
    "s = Sheet()\ns.set('A1', '5')\ns.set('B2', '-3')\ns.set('C1', '=min(B2:A1)')\nreturn s.get('C1')",
    "s = Sheet()\ns.set('A1', '7')\ntry:\n    s.set('A1', '=(1')\nexcept ValueError:\n    pass\nreturn s.get('A1')",
    "Sheet().set('A100', '1')",
]

def gen(rng):
    cells = ["A1", "A2", "B1", "B2", "C1", "C3"]
    def formula(depth=0):
        roll = rng.random()
        if depth > 2 or roll < 0.3:
            return rng.choice(["1", "2.5", "0", "7", "a1"] + cells)
        if roll < 0.55:
            return f"{formula(depth + 1)} {rng.choice('+-*/')} {formula(depth + 1)}"
        if roll < 0.62:
            return "-" + formula(depth + 1)
        if roll < 0.7:
            return f"({formula(depth + 1)})"
        a, b = rng.choice(cells), rng.choice(cells)
        return f"{rng.choice(['SUM', 'min', 'MAX', 'avg'])}({a}:{b})" if rng.random() < 0.8 else f"SUM({a})"
    lines = ["s = Sheet()", "out = []"]
    for _ in range(rng.randint(1, 7)):
        content = rng.choice(["1", "-3", "4", " 2.5 ", "=" + formula(), "=" + formula(), "=" + formula(), "",
                              "=1+", "abc", "=FOO(A1)", "=A1:B2", "=2..5", "1e3"])
        lines.append(f"out.append(T(s.set, {rng.choice(cells + ['c1', 'AA1'])!r}, {content!r}))")
    lines.append(f"out.append([s.get(c) for c in {cells!r}])")
    lines.append("return out")
    return "\n".join(lines)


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


ADDED = {'ascii_digits_only': ["s = Sheet()\nout = [T(s.set, 'A1', '٣')]\nout.append(s.get('A1'))\nreturn out", "s = Sheet()\nout = [T(s.set, 'A1', '１２')]\nout.append(s.get('A1'))\nreturn out", "s = Sheet()\nout = [T(s.set, 'A1', '1.٣')]\nout.append(s.get('A1'))\nreturn out", "s = Sheet()\nout = [T(s.set, 'A1', '-٣')]\nout.append(s.get('A1'))\nreturn out", "s = Sheet()\nout = [T(s.set, 'A1', '=٣+1')]\nout.append(s.get('A1'))\nreturn out", "s = Sheet()\nout = [T(s.set, 'A1', '=1.٣')]\nout.append(s.get('A1'))\nreturn out"]}


class TestAddedCases(unittest.TestCase):
    """Cases added after the runs, each one written in the prompt or the plan (docs/verification_log.md)."""

    def check(self, name):
        for body in ADDED[name]:
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)

    def test_added_ascii_digits_only(self):
        self.check('ascii_digits_only')
