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
