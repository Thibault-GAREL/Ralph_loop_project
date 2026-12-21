"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import bank as agent
import _oracle_m2_bank as oracle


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
    "b = Bank()\nb.open('a')\nreturn [b.balance('a'), b.history('a')]",
    "b = Bank()\nb.open('a')\nb.open('a')",
    "Bank().balance('nobody')",
    "b = Bank()\nb.open('a')\nb.deposit('a', 500)\nb.withdraw('a', 200)\nreturn [b.balance('a'), b.history('a')]",
    "b = Bank()\nb.open('a', overdraft=100)\nb.withdraw('a', 100)\nb.withdraw('a', 1)",
    "b = Bank()\nb.open('a')\nb.open('b')\nb.deposit('a', 1000)\nb.transfer('a', 'b', 250)\nreturn [b.history('a'), b.history('b')]",
    "b = Bank()\nb.open('a')\nb.deposit('a', 1000)\nb.interest('1.5')\nreturn b.history('a')",
    "Bank().interest('0')",
    "b = Bank()\nb.open('a')\nb.deposit('a', 10)\nb.deposit('a', 20)\nreturn [b.undo(), b.undo(), b.balance('a')]",
    "Bank().open('a', overdraft=-1)",
    "Bank().open('')",
    "b = Bank()\nb.open('a')\nb.deposit('a', True)",
    "b = Bank()\nb.open('a')\ntry:\n    b.withdraw('a', 5)\nexcept RuntimeError:\n    pass\nreturn [b.balance('a'), b.history('a')]",
    "b = Bank()\nb.open('a')\nb.transfer('a', 'zz', -1)",
    "b = Bank()\nb.open('a')\nb.transfer('a', 'a', 0)",
    "b = Bank()\nb.open('a')\nb.open('b')\nb.deposit('a', 250)\nb.deposit('b', 350)\nb.interest('2')\nreturn [b.history('a'), b.history('b')]",
    "b = Bank()\nb.open('a', overdraft=50)\nb.withdraw('a', 10)\nb.interest('5')\nreturn b.history('a')",
    "b = Bank()\nb.open('a')\nb.undo()\nreturn b.balance('a')",
    "b = Bank()\nb.open('a')\ntry:\n    b.withdraw('a', 5)\nexcept RuntimeError:\n    pass\nreturn b.undo()",
    "b = Bank()\nb.open('a')\nb.interest('1')\nreturn [b.undo(), b.undo()]",
    'Bank().undo()',
]

def gen(rng):
    lines = ["b = Bank()", "out = []"]
    names = ["a", "b", "c"]
    for _ in range(rng.randint(1, 12)):
        op = rng.choice(["open", "open", "deposit", "deposit", "withdraw", "transfer", "interest", "undo", "balance", "history"])
        acc = rng.choice(names + ["zz", ""])
        amount = rng.choice([1, 5, 37, 50, 99, 250, 1000, 1234, 0, -5, "True", "2.5"])
        if op == "open":
            call = f"b.open, {acc!r}, {rng.choice([0, 0, 100, 1000, -1])}"
        elif op in ("deposit", "withdraw"):
            call = f"b.{op}, {acc!r}, {amount}"
        elif op == "transfer":
            call = f"b.transfer, {acc!r}, {rng.choice(names + ['zz'])!r}, {amount}"
        elif op == "interest":
            call = f"b.interest, {rng.choice(['1', '2.5', '0.5', '10', '1.7', '3.33', '7', '0', '-1', '1e2'])!r}"
        elif op == "undo":
            call = "b.undo"
        else:
            call = f"b.{op}, {acc!r}"
        lines.append(f"out.append(T({call}))")
    lines.append("out.append({n: (T(b.balance, n), T(b.history, n)) for n in " + repr(names) + "})")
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


STEPS = [(["b = Bank()\nb.open('a')\nreturn [b.balance('a'), b.history('a')]", "b = Bank()\nb.open('a')\nb.open('a')", "Bank().balance('nobody')", "Bank().open('a', overdraft=-1)", "Bank().open('')"], '', 150), (["b = Bank()\nb.open('a')\nb.deposit('a', 500)\nb.withdraw('a', 200)\nreturn [b.balance('a'), b.history('a')]", "b = Bank()\nb.open('a', overdraft=100)\nb.withdraw('a', 100)\nb.withdraw('a', 1)", "b = Bank()\nb.open('a')\nb.deposit('a', True)", "b = Bank()\nb.open('a')\ntry:\n    b.withdraw('a', 5)\nexcept RuntimeError:\n    pass\nreturn [b.balance('a'), b.history('a')]"], '', 150), (["b = Bank()\nb.open('a')\nb.open('b')\nb.deposit('a', 1000)\nb.transfer('a', 'b', 250)\nreturn [b.history('a'), b.history('b')]", "b = Bank()\nb.open('a')\nb.transfer('a', 'zz', -1)", "b = Bank()\nb.open('a')\nb.transfer('a', 'a', 0)"], '', 150), (["b = Bank()\nb.open('a')\nb.deposit('a', 1000)\nb.interest('1.5')\nreturn b.history('a')", "Bank().interest('0')", "b = Bank()\nb.open('a')\nb.open('b')\nb.deposit('a', 250)\nb.deposit('b', 350)\nb.interest('2')\nreturn [b.history('a'), b.history('b')]", "b = Bank()\nb.open('a', overdraft=50)\nb.withdraw('a', 10)\nb.interest('5')\nreturn b.history('a')"], '', 150), (["b = Bank()\nb.open('a')\nb.deposit('a', 10)\nb.deposit('a', 20)\nreturn [b.undo(), b.undo(), b.balance('a')]", "b = Bank()\nb.open('a')\nb.undo()\nreturn b.balance('a')", "b = Bank()\nb.open('a')\ntry:\n    b.withdraw('a', 5)\nexcept RuntimeError:\n    pass\nreturn b.undo()", "b = Bank()\nb.open('a')\nb.interest('1')\nreturn [b.undo(), b.undo()]", 'Bank().undo()'], '', 150)]


class TestSteps(unittest.TestCase):
    """One test per step of PLAN.md: how many steps are really done."""

    def check(self, k):
        fixed, gen_source, n = STEPS[k - 1]
        for body in fixed:
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)
        if gen_source:
            namespace = {}
            exec(gen_source, namespace)
            rng = random.Random(1000 + k)
            for _ in range(n):
                body = namespace["gen"](rng)
                self.assertEqual(run(body, agent), run(body, oracle), msg=body)

    def test_step1(self):
        self.check(1)

    def test_step2(self):
        self.check(2)

    def test_step3(self):
        self.check(3)

    def test_step4(self):
        self.check(4)

    def test_step5(self):
        self.check(5)
