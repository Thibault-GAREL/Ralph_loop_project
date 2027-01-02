"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import csvrow as agent
import _oracle_a6_csvrow as oracle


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
    "return parse_row('a,b, c ')",
    'return parse_row(\'a;"b;c";d\')',
    'return parse_row(\'"x;y",z\')',
    'return parse_row(\'"he said ""hi"""\')',
    "return parse_row('a,,b')",
    'return parse_row(\'"",x\')',
    'return parse_row(\'" x ",y\')',
    'return parse_row(\'"abc\')',
    'return parse_row(\'"a"x,b\')',
    'return parse_row(\'a"b,c\')',
    "return parse_row('1;2;3')",
    "return parse_row('a,b,')",
    'return parse_row(\'"q" z;w\')',
    'return parse_row(\'a;b"\')',
    "return parse_row(' ; ')",
]

def gen(rng):
    delimiter = rng.choice([",", ";"])
    def field():
        kind = rng.choice(["plain", "plain", "spaced", "empty", "quoted", "quoted_special"])
        if kind == "plain":
            return rng.choice(["a", "12", "x y", "3.5"])
        if kind == "spaced":
            return rng.choice([" a", "b ", "  c  ", "\tv"])
        if kind == "empty":
            return rng.choice(["", " "])
        inner = rng.choice(["", " p ", "q", "with, comma", "with; semi", 'say ""hi""', '""'])
        return rng.choice(["", " "]) + '"' + inner + '"' + rng.choice(["", " "])
    fields = [field() for _ in range(rng.randint(1, 5))]
    if delimiter == ";" and not any(";" in f and not f.strip().startswith('"') for f in fields) and len(fields) == 1:
        fields.append("z")
    line = delimiter.join(fields)
    roll = rng.random()
    if roll < 0.05:
        line = line + ' "broken'
    elif roll < 0.08:
        line = '"a"b' + delimiter + line
    return f"return parse_row({line!r})"


def unshown(body):
    import re
    line = eval(re.fullmatch(r"return parse_row\((.*)\)", body).group(1))
    return not line.strip() or "\t" in line or re.search(r'(^|[,;])\s+"|"\s+([,;]|$)', line) is not None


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
