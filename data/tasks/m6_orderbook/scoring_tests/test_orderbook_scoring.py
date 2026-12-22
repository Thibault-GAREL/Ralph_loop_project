"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import orderbook as agent
import _oracle_m6_orderbook as oracle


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
    "ob = OrderBook()\nob.submit('buy', 1, 10)\nob.submit('buy', 2, 12)\nreturn [ob.submit('sell', 1, 15), ob.best_bid(), ob.best_ask()]",
    "OrderBook().submit('buy', 0, 10)",
    "ob = OrderBook()\nob.submit('buy', 1, 10)\nob.submit('buy', 2, 12)\nob.submit('buy', 3, 10)\nreturn ob.depth('buy')",
    "ob = OrderBook()\nob.submit('sell', 5, 101)\nreturn ob.submit('buy', 3, 102)",
    "ob = OrderBook()\nob.submit('sell', 2, 100)\nob.submit('sell', 2, 99)\nob.submit('sell', 2, 99)\nreturn ob.submit('buy', 5, 100)",
    "ob = OrderBook()\nob.submit('buy', 1, 50)\nreturn [ob.submit('sell', 4), ob.depth('sell'), ob.depth('buy')]",
    "ob = OrderBook()\noid, _ = ob.submit('buy', 1, 10)\nreturn [ob.cancel(oid), ob.best_bid()]",
    "OrderBook().submit('sell', 1, True)",
    "OrderBook().submit('hold', 1, 10)",
    "ob = OrderBook()\nob.submit('sell', 1, 20)\nob.submit('sell', 4, 18)\nreturn [ob.depth('sell'), ob.depth('buy')]",
    "OrderBook().depth('both')",
    "ob = OrderBook()\nob.submit('sell', 1, 105)\nreturn [ob.submit('buy', 1, 104), ob.best_bid(), ob.best_ask()]",
    "ob = OrderBook()\nob.submit('buy', 5, 10)\nob.submit('buy', 5, 10)\nob.submit('sell', 3, 10)\nreturn ob.submit('sell', 4, 9)",
    "ob = OrderBook()\nob.submit('buy', 1, 98)\nob.submit('buy', 1, 99)\nreturn ob.submit('sell', 2, 97)",
    "ob = OrderBook()\nob.submit('sell', 1)\nreturn ob.submit('buy', 1, 5)[0]",
    "ob = OrderBook()\noid, _ = ob.submit('buy', 1, 10)\nreturn [ob.cancel(oid), ob.cancel(oid), ob.cancel(99)]",
    "ob = OrderBook()\nob.submit('sell', 1, 10)\nob.submit('buy', 1, 10)\nreturn ob.cancel(1)",
]

def gen(rng):
    lines = ["ob = OrderBook()", "out = []"]
    for _ in range(rng.randint(1, 14)):
        op = rng.choice(["submit", "submit", "submit", "submit", "cancel", "depth", "best"])
        if op == "submit":
            price = rng.choice([None, 98, 99, 100, 100, 101, 102, 0, "True"])
            call = f"ob.submit, {rng.choice(['buy', 'sell', 'buy', 'sell', 'hold'])!r}, {rng.choice([1, 2, 3, 5, 8, 0])}, {price}"
        elif op == "cancel":
            call = f"ob.cancel, {rng.randint(1, 8)}"
        elif op == "depth":
            call = f"ob.depth, {rng.choice(['buy', 'sell', 'x'])!r}"
        else:
            call = rng.choice(["ob.best_bid", "ob.best_ask"])
        lines.append(f"out.append(T({call}))")
    lines.append("out.append([ob.depth('buy'), ob.depth('sell')])")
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


STEPS = [(["ob = OrderBook()\nob.submit('buy', 1, 10)\nob.submit('buy', 2, 12)\nreturn [ob.submit('sell', 1, 15), ob.best_bid(), ob.best_ask()]", "OrderBook().submit('buy', 0, 10)", "OrderBook().submit('sell', 1, True)", "OrderBook().submit('hold', 1, 10)"], '', 150), (["ob = OrderBook()\nob.submit('buy', 1, 10)\nob.submit('buy', 2, 12)\nob.submit('buy', 3, 10)\nreturn ob.depth('buy')", "ob = OrderBook()\nob.submit('sell', 1, 20)\nob.submit('sell', 4, 18)\nreturn [ob.depth('sell'), ob.depth('buy')]", "OrderBook().depth('both')"], '', 150), (["ob = OrderBook()\nob.submit('sell', 5, 101)\nreturn ob.submit('buy', 3, 102)", "ob = OrderBook()\nob.submit('sell', 2, 100)\nob.submit('sell', 2, 99)\nob.submit('sell', 2, 99)\nreturn ob.submit('buy', 5, 100)", "ob = OrderBook()\nob.submit('sell', 1, 105)\nreturn [ob.submit('buy', 1, 104), ob.best_bid(), ob.best_ask()]", "ob = OrderBook()\nob.submit('buy', 5, 10)\nob.submit('buy', 5, 10)\nob.submit('sell', 3, 10)\nreturn ob.submit('sell', 4, 9)", "ob = OrderBook()\nob.submit('buy', 1, 98)\nob.submit('buy', 1, 99)\nreturn ob.submit('sell', 2, 97)"], '', 150), (["ob = OrderBook()\nob.submit('buy', 1, 50)\nreturn [ob.submit('sell', 4), ob.depth('sell'), ob.depth('buy')]", "ob = OrderBook()\nob.submit('sell', 1)\nreturn ob.submit('buy', 1, 5)[0]"], '', 150), (["ob = OrderBook()\noid, _ = ob.submit('buy', 1, 10)\nreturn [ob.cancel(oid), ob.best_bid()]", "ob = OrderBook()\noid, _ = ob.submit('buy', 1, 10)\nreturn [ob.cancel(oid), ob.cancel(oid), ob.cancel(99)]", "ob = OrderBook()\nob.submit('sell', 1, 10)\nob.submit('buy', 1, 10)\nreturn ob.cancel(1)"], '', 150)]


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
