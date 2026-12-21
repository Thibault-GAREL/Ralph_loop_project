"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import inventory as agent
import _oracle_c3_inventory as oracle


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
    "inv = Inventory()\ninv.receive('pen', 10, 100)\ninv.receive('pen', 10, 150)\nreturn [inv.ship('pen', 15), inv.lots('pen')]",
    "inv = Inventory()\ninv.receive('a', 2, 5)\ninv.receive('a', 3, 5)\nreturn inv.lots('a')",
    "inv = Inventory()\ninv.receive('a', 2, 5)\ninv.ship('a', 3)",
    "inv = Inventory()\ninv.set_minimum('b', 5)\ninv.set_minimum('a', 1)\ninv.receive('a', 1, 0)\nreturn inv.alerts()",
    "inv = Inventory()\ninv.receive('a', 5, 10)\ninv.receive('a', 5, 20)\nreturn [inv.write_off('a', 7), inv.lots('a')]",
    "inv = Inventory()\ninv.receive('a', 1, 5)\ninv.receive('a', 1, 6)\ninv.receive('a', 1, 5)\nreturn inv.lots('a')",
    "inv = Inventory()\ninv.receive('a', 2, 5)\ninv.receive('a', 2, 7)\ninv.write_off('a', 2)\ninv.receive('a', 1, 5)\nreturn inv.lots('a')",
    "inv = Inventory()\ninv.receive('a', 2, 5)\ntry:\n    inv.ship('a', 9)\nexcept RuntimeError:\n    pass\nreturn [inv.stock('a'), inv.value()]",
    "return Inventory().stock('ghost')",
    "Inventory().receive('a', True, 1)",
    "inv = Inventory()\ninv.set_minimum('a', 3)\ninv.set_minimum('a', 0)\nreturn inv.alerts()",
]

def gen(rng):
    lines = ["inv = Inventory()", "out = []"]
    skus = ["a", "b"]
    for _ in range(rng.randint(1, 12)):
        op = rng.choice(["receive", "receive", "receive", "ship", "ship", "write_off", "set_minimum", "alerts", "value", "lots", "stock"])
        sku = rng.choice(skus + ([""] if rng.random() < 0.05 else []))
        if op == "receive":
            call = f"inv.receive, {sku!r}, {rng.choice([1, 2, 5, 10, 0, -1])}, {rng.choice([0, 5, 5, 7, 100, -1])}"
        elif op in ("ship", "write_off"):
            call = f"inv.{op}, {sku!r}, {rng.choice([1, 2, 3, 6, 15, 0])}"
        elif op == "set_minimum":
            call = f"inv.set_minimum, {sku!r}, {rng.choice([0, 1, 4, 10, -2])}"
        elif op == "alerts":
            call = "inv.alerts"
        elif op == "value":
            call = "inv.value" + (f", {sku!r}" if rng.random() < 0.5 else "")
        else:
            call = f"inv.{op}, {sku!r}"
        lines.append(f"out.append(T({call}))")
    lines.append("out.append([inv.lots(s) for s in " + repr(skus) + "])")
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
