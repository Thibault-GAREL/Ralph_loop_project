"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import pages as agent
import _oracle_a5_pages as oracle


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
    "return parse_pages('1-3,5', 10)",
    "return parse_pages('5, 3, 3', 10)",
    "return parse_pages('8-', 10)",
    "return parse_pages('-2', 10)",
    "return parse_pages('all', 3)",
    "return parse_pages('5-3', 10)",
    "return parse_pages('11', 10)",
    "return parse_pages('1,,2', 10)",
    "return parse_pages('0', 5)",
    "return parse_pages('', 5)",
    "return parse_pages('1-3-5', 9)",
]

def gen(rng):
    max_page = rng.choice([1, 3, 10, 25]) if rng.random() > 0.03 else rng.choice([0, -2, "True"])
    def part():
        a, b = rng.randint(0, 27), rng.randint(0, 27)
        return rng.choice([str(a), f"{a}-{b}", f"{min(a, b)}-{max(a, b)}", f"{a}-", f"-{b}", f"{a} - {b}", f" {a} "])
    if rng.random() < 0.08:
        text = rng.choice(["all", "ALL", "*", " all ", "", ",", "-", "1--2", "a-b", "1,,", "1;2", "1-2-3"])
    else:
        text = ",".join(part() for _ in range(rng.randint(1, 4)))
    return f"return parse_pages({text!r}, {max_page})"


def unshown(body):
    import re
    text, max_page = re.fullmatch(r"return parse_pages\((.*), (.*)\)", body).groups()
    text = eval(text)
    return ("*" in text or text.strip() != text.strip().lower() or re.search(r"\s-|-\s", text) is not None
            or max_page in ("0", "-2", "True"))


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
