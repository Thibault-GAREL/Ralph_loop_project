"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import calendar_rooms as agent
import _oracle_m4_calendar as oracle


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
    "c = Calendar(['red', 'blue'])\nreturn [c.book('red', 540, 600, 'ana'), c.book('blue', 540, 600, 'bo')]",
    "Calendar(['red']).book('red', 545, 600, 'ana')",
    "c = Calendar(['red'])\nc.book('red', 540, 600, 'ana')\nc.book('red', 585, 615, 'bo')",
    "c = Calendar(['red'])\nc.book('red', 540, 600, 'ana')\nreturn c.book('red', 600, 660, 'bo')",
    "c = Calendar(['red', 'blue'])\nc.book('red', 540, 600, 'ana')\nc.book('blue', 570, 630, 'ana')",
    "c = Calendar(['red'])\na = c.book('red', 540, 600, 'ana')\nc.cancel(a)\nreturn c.book('red', 540, 600, 'bo')",
    "c = Calendar(['red'])\nc.book('red', 540, 600, 'ana')\nc.book('red', 660, 720, 'bo')\nreturn c.free_slots('red', 60)",
    "c = Calendar(['red', 'blue'])\nc.book('red', 600, 615, 'x')\nc.book('blue', 480, 495, 'x')\nreturn c.bookings_of('x')",
    "Calendar(['red']).book('green', 1, 0, '')",
    "Calendar(['red', 'red'])",
    "c = Calendar(['red'])\nc.book('red', 540, 600, 'ana')\ntry:\n    c.book('red', 540, 555, 'bo')\nexcept RuntimeError:\n    pass\nreturn c.book('red', 600, 615, 'bo')",
    "c = Calendar(['red', 'blue'])\nc.book('red', 540, 600, 'ana')\nreturn c.book('blue', 600, 630, 'ana')",
    "c = Calendar(['red'])\na = c.book('red', 480, 495, 'x')\nc.cancel(a)\nreturn c.book('red', 480, 495, 'x')",
    "c = Calendar(['red'])\nc.cancel(c.book('red', 480, 495, 'x'))\nc.cancel(1)",
    "return Calendar(['red']).free_slots('red', 720)",
    "Calendar(['red']).free_slots('red', 20)",
    "c = Calendar(['b', 'a'])\nc.book('b', 600, 615, 'x')\nc.book('b', 480, 495, 'y')\nc.book('a', 480, 495, 'z')\nreturn [c.bookings_of('x'), c.free_slots('b', 15)]",
    "return Calendar(['a']).bookings_of('ghost')",
]

def gen(rng):
    lines = ["c = Calendar(['red', 'blue'])", "out = []"]
    for _ in range(rng.randint(1, 12)):
        op = rng.choice(["book", "book", "book", "book", "cancel", "free_slots", "bookings_of"])
        if op == "book":
            start = rng.choice([480, 495, 540, 585, 600, 660, 1140, 1185, 470, 545])
            end = start + rng.choice([15, 30, 45, 60, 0, -15, 20])
            call = f"c.book, {rng.choice(['red', 'red', 'blue', 'green'])!r}, {start}, {end}, {rng.choice(['ana', 'bo', 'cy', ''])!r}"
        elif op == "cancel":
            call = f"c.cancel, {rng.randint(1, 6)}"
        elif op == "free_slots":
            call = f"c.free_slots, {rng.choice(['red', 'blue', 'green'])!r}, {rng.choice([15, 30, 60, 120, 720, 20, 0])}"
        else:
            call = f"c.bookings_of, {rng.choice(['ana', 'bo', 'cy'])!r}"
        lines.append(f"out.append(T({call}))")
    lines.append("out.append([c.free_slots('red', 15), c.free_slots('blue', 15)])")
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


STEPS = [(["c = Calendar(['red', 'blue'])\nreturn [c.book('red', 540, 600, 'ana'), c.book('blue', 540, 600, 'bo')]", "Calendar(['red']).book('red', 545, 600, 'ana')", "Calendar(['red']).book('green', 1, 0, '')", "Calendar(['red', 'red'])"], '', 150), (["c = Calendar(['red'])\nc.book('red', 540, 600, 'ana')\nc.book('red', 585, 615, 'bo')", "c = Calendar(['red'])\nc.book('red', 540, 600, 'ana')\nreturn c.book('red', 600, 660, 'bo')", "c = Calendar(['red'])\nc.book('red', 540, 600, 'ana')\ntry:\n    c.book('red', 540, 555, 'bo')\nexcept RuntimeError:\n    pass\nreturn c.book('red', 600, 615, 'bo')"], '', 150), (["c = Calendar(['red', 'blue'])\nc.book('red', 540, 600, 'ana')\nc.book('blue', 570, 630, 'ana')", "c = Calendar(['red', 'blue'])\nc.book('red', 540, 600, 'ana')\nreturn c.book('blue', 600, 630, 'ana')"], '', 150), (["c = Calendar(['red'])\na = c.book('red', 540, 600, 'ana')\nc.cancel(a)\nreturn c.book('red', 540, 600, 'bo')", "c = Calendar(['red'])\na = c.book('red', 480, 495, 'x')\nc.cancel(a)\nreturn c.book('red', 480, 495, 'x')", "c = Calendar(['red'])\nc.cancel(c.book('red', 480, 495, 'x'))\nc.cancel(1)"], '', 150), (["c = Calendar(['red'])\nc.book('red', 540, 600, 'ana')\nc.book('red', 660, 720, 'bo')\nreturn c.free_slots('red', 60)", "return Calendar(['red']).free_slots('red', 720)", "Calendar(['red']).free_slots('red', 20)"], '', 150), (["c = Calendar(['red', 'blue'])\nc.book('red', 600, 615, 'x')\nc.book('blue', 480, 495, 'x')\nreturn c.bookings_of('x')", "c = Calendar(['b', 'a'])\nc.book('b', 600, 615, 'x')\nc.book('b', 480, 495, 'y')\nc.book('a', 480, 495, 'z')\nreturn [c.bookings_of('x'), c.free_slots('b', 15)]", "return Calendar(['a']).bookings_of('ghost')"], '', 150)]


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

    def test_step6(self):
        self.check(6)
