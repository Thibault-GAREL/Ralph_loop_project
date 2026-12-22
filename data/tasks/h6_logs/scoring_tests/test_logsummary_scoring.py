"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import logsummary as agent
import _oracle_h6_logs as oracle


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
    "return summarize(['t1 info 120 started', 't2 ERROR 1500 disk full', '# comment', ''])",
    "return summarize(['t1 error 10 ' + 'x' * 50])",
    "return summarize(['t1 TRACE 5 hello'])",
    'return summarize([])',
    "return summarize(['a ERROR 1 boom', 'b ERROR 2 boom', 'c error 3 other'])",
    "return summarize(['a INFO -5 x'])",
    "return summarize(['a INFO 5'])",
    "return summarize([f't ERROR 1 e{k}' for k in range(6)])",
]

def gen(rng):
    lines = []
    for _ in range(rng.randint(0, 8)):
        level = rng.choice(["info", "INFO", "debug", "WARN", "error", "ERROR", "Error"])
        duration = rng.choice(["0", "5", "999", "1000", "1001", "2500", "12"])
        message = rng.choice(["ok", "disk full", "timeout on db", "x" * 41, "y" * 37 + "zzz", "a b  c"])
        lines.append(f"t{rng.randint(0, 9)} {level} {duration} {message}")
    if rng.random() < 0.3:
        lines.insert(rng.randint(0, len(lines)), rng.choice(["", "   ", "# note", "#"]))
    if rng.random() < 0.04:
        lines.append(rng.choice(["t1 TRACE 5 x", "t1 INFO five x", "t1 INFO -1 x", "t1 INFO 5", "t1  INFO 5 x"]))
    return f"return summarize({lines!r})"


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
