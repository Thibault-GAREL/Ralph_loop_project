"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import semver as agent
import _oracle_s4_semver as oracle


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
    "return parse('1.2.3-alpha.1+exp.sha.5114f85')",
    "return compare('1.0.0-alpha', '1.0.0')",
    "return sort_versions(['1.0.0', '1.0.0-beta', '0.9.12', '1.0.0-alpha.1'])",
    "return parse('01.2.3')",
    "return compare('1.0.0-rc.10', '1.0.0-rc.2')",
    "return compare('1.0.0-1', '1.0.0-alpha')",
    "return compare('1.0.0-alpha', '1.0.0-alpha.1')",
    "return compare('1.0.0+a', '1.0.0+b')",
    "return parse('v1.0.0')",
    "return parse('1.0.0+007')",
]

def gen(rng):
    def version():
        core = ".".join(rng.choice(["0", "1", "2", "10", "01"] if rng.random() < 0.05 else ["0", "1", "2", "10"])
                        for _ in range(3))
        if rng.random() < 0.6:
            ids = [rng.choice(["alpha", "beta", "rc", "1", "2", "10", "0", "x-y", "a1"] +
                              (["01", ""] if rng.random() < 0.05 else [])) for _ in range(rng.randint(1, 3))]
            core += "-" + ".".join(ids)
        if rng.random() < 0.3:
            core += "+" + ".".join(rng.choice(["build", "001", "sha5", "x"]) for _ in range(rng.randint(1, 2)))
        if rng.random() < 0.02:
            core = rng.choice(["v", " ", ""]) + core
        return core

    roll = rng.random()
    if roll < 0.3:
        return f"return parse({version()!r})"
    if roll < 0.75:
        return f"return compare({version()!r}, {version()!r})"
    return f"return sort_versions({[version() for _ in range(rng.randint(2, 6))]!r})"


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
