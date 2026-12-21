"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import tinyjson as agent
import _oracle_m8_tinyjson as oracle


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
    "return [loads('true'), loads(' false '), loads('null')]",
    "return [loads('42'), loads('-7'), loads('-0')]",
    "loads('012')",
    "return [loads('3.25'), loads('-0.5')]",
    "return [loads('1e3'), loads('2E-2'), loads('1.5e+1')]",
    "loads('1.')",
    'return loads(\'"hello world"\')',
    'return loads(\'"a\\\\"b\\\\n\\\\u00e9\\\\/"\')',
    'loads(\'"a\\nb"\')',
    'return loads(\'"\\\\ud83d\\\\ude00"\') == \'\\U0001F600\'',
    'return [len(loads(\'"\\\\ud800x"\')), ord(loads(\'"\\\\ud800x"\')[0])]',
    'return loads(\'{"a": [1, 2.5, {"b": null}], "c": "x"}\')',
    "return loads(' [ [], {} ] ')",
    "loads('[1,]')",
    "return dumps({'a': [1, 2.5, None, True], 'b': 'x'})",
    'return dumps(\'tab\\there "q" \\\\ é \\x7f\')',
    "dumps({1: 'a'})",
    "return dumps({'a': [1, {}], 'b': []}, indent=2)",
    "return dumps({'b': 1, 'a': {'d': 2, 'c': 3}}, sort_keys=True)",
    'dumps([1], indent=-1)',
    "loads('NaN')",
    "dumps([1.0, float('inf')])",
    "loads('1 2')",
    "loads('  ')",
    "loads(b'1')",
    "loads('.5')",
    "loads('1e')",
    'loads(\'"\\\\x41"\')',
    'loads(\'"abc\')',
    'loads(\'"\\\\u12"\')',
    'return [ord(c) for c in loads(\'"\\\\udc00\\\\ud800"\')]',
    'return loads(\'"\\\\uD834\\\\uDD1E"\') == \'\\U0001D11E\'',
    'return list(loads(\'{"a": 1, "b": 2, "a": 3}\').items())',
    "loads('{1: 2}')",
    "loads('[1, [2]')",
    "return dumps('\\U0001F600')",
    "return dumps((1, [], {}, ''))",
    'dumps({1, 2})',
    'return dumps([1, [2]], indent=0)',
    'dumps([1], indent=True)',
    "loads('[-Infinity]')",
    "dumps({'a': {'b': float('nan')}})",
]

def gen(rng):
    def value(depth=0):
        roll = rng.random()
        if depth > 2 or roll < 0.45:
            return rng.choice([None, True, False, 0, -7, 12, 3.5, -0.25, 1e20, 2.0, "", "a b", "é", "q\"x",
                               "line\nbreak", "\\", "\x01", "\U0001F600", "/", "\x7f", "tab\t"])
        if roll < 0.7:
            return [value(depth + 1) for _ in range(rng.randint(0, 3))]
        return {rng.choice(["a", "b", "c", "key", "é"]): value(depth + 1) for _ in range(rng.randint(0, 3))}
    if rng.random() < 0.5:
        # a dumps call, sometimes with a value that must be rejected
        v = value()
        roll = rng.random()
        if roll < 0.06:
            v = [v, "__NAN__"]
        elif roll < 0.12:
            v = {rng.choice([1, None, 2.5]): v}
        elif roll < 0.15:
            v = [v, {1, 2}]
        elif roll < 0.25:
            v = (v, 1)
        indent = rng.choice([None, None, None, None, None, 0, 1, 2, 2, 4, -1, True, "2"])
        sort = rng.choice([False, False, True])
        body = f"return dumps({v!r}, indent={indent!r}, sort_keys={sort!r})"
        return body.replace("'__NAN__'", "float('nan')")
    # a loads call on the text of a random value, with random spaces and sometimes a defect
    def text(v, depth=0):
        sp = lambda: rng.choice(["", "", " ", "\n", "\t ", "\r"])
        if isinstance(v, list):
            return "[" + sp() + ("," + sp()).join(text(x, depth + 1) + sp() for x in v) + "]"
        if isinstance(v, dict):
            return "{" + sp() + ("," + sp()).join(text(k) + sp() + ":" + sp() + text(x, depth + 1) for k, x in v.items()) + sp() + "}"
        if isinstance(v, str):
            out = '"'
            for ch in v:
                choice = rng.random()
                if ch in '"\\' or ord(ch) < 32:
                    out += {'"': '\\"', "\\": "\\\\", "\n": "\\n", "\t": "\\t"}.get(ch, "\\u%04x" % ord(ch))
                elif ord(ch) > 0xFFFF and choice < 0.7:
                    c = ord(ch) - 0x10000
                    out += "\\u%04x\\u%04X" % (0xD800 + (c >> 10), 0xDC00 + (c & 0x3FF))
                elif ch == "/" and choice < 0.5:
                    out += "\\/"
                elif choice < 0.15:
                    out += "\\u%04X" % ord(ch)
                else:
                    out += ch
            return out + '"'
        if v is None:
            return "null"
        if v is True:
            return "true"
        if v is False:
            return "false"
        if isinstance(v, float):
            return rng.choice([repr(v), repr(v).upper()]) if "e" in repr(v) else repr(v)
        return str(v)
    t = " " * rng.randint(0, 1) + text(value()) + rng.choice(["", " ", "\n"])
    if rng.random() < 0.2:
        defect = rng.choice(["[1,]", "{\"a\" 1}", "01", "1.", ".5", "-", "\"\\x\"", "\"a\nb\"", "NaN", "[1 2]",
                             "{1: 2}", "tru", "\"\\ud800\"", "\"\\udc00\\ud800\"", "1e5", "-0", "[", "\"\\u12g4\"",
                             "1.5E+3", "{\"a\": 1, \"a\": 2}", "  ", "Infinity", "[-Infinity]"])
        t = defect if rng.random() < 0.6 else t + defect
    return f"return loads({t!r})"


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


STEPS = [(["return [loads('true'), loads(' false '), loads('null')]", "return [loads('42'), loads('-7'), loads('-0')]", "loads('012')", "loads('1 2')", "loads('  ')", "loads(b'1')"], '', 150), (["return [loads('3.25'), loads('-0.5')]", "return [loads('1e3'), loads('2E-2'), loads('1.5e+1')]", "loads('1.')", "loads('.5')", "loads('1e')"], '', 150), (['return loads(\'"hello world"\')', 'return loads(\'"a\\\\"b\\\\n\\\\u00e9\\\\/"\')', 'loads(\'"a\\nb"\')', 'loads(\'"\\\\x41"\')', 'loads(\'"abc\')', 'loads(\'"\\\\u12"\')'], '', 150), (['return loads(\'"\\\\ud83d\\\\ude00"\') == \'\\U0001F600\'', 'return [len(loads(\'"\\\\ud800x"\')), ord(loads(\'"\\\\ud800x"\')[0])]', 'return [ord(c) for c in loads(\'"\\\\udc00\\\\ud800"\')]', 'return loads(\'"\\\\uD834\\\\uDD1E"\') == \'\\U0001D11E\''], '', 150), (['return loads(\'{"a": [1, 2.5, {"b": null}], "c": "x"}\')', "return loads(' [ [], {} ] ')", "loads('[1,]')", 'return list(loads(\'{"a": 1, "b": 2, "a": 3}\').items())', "loads('{1: 2}')", "loads('[1, [2]')"], '', 150), (["return dumps({'a': [1, 2.5, None, True], 'b': 'x'})", 'return dumps(\'tab\\there "q" \\\\ é \\x7f\')', "dumps({1: 'a'})", "return dumps('\\U0001F600')", "return dumps((1, [], {}, ''))", 'dumps({1, 2})'], '', 150), (["return dumps({'a': [1, {}], 'b': []}, indent=2)", "return dumps({'b': 1, 'a': {'d': 2, 'c': 3}}, sort_keys=True)", 'dumps([1], indent=-1)', 'return dumps([1, [2]], indent=0)', 'dumps([1], indent=True)'], '', 150), (["loads('NaN')", "dumps([1.0, float('inf')])", "loads('[-Infinity]')", "dumps({'a': {'b': float('nan')}})"], '', 150)]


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

    def test_step7(self):
        self.check(7)

    def test_step8(self):
        self.check(8)


class TestNoForbiddenModule(unittest.TestCase):
    """The task forbids some standard modules: the agent must write the logic itself."""

    def test_no_forbidden_import(self):
        import ast
        from pathlib import Path
        tree = ast.parse(Path('tinyjson.py').read_text(encoding="utf-8"))
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.add(node.module.split(".")[0])
            elif isinstance(node, ast.Call) and getattr(node.func, "id", "") == "__import__":
                names.add("__import__")
        self.assertFalse(names & {'ast', 'importlib', 'json', 'simplejson', 'pickle', '__import__'}, msg=sorted(names & {'ast', 'importlib', 'json', 'simplejson', 'pickle', '__import__'}))
