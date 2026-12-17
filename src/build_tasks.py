"""Build task folders from compact specs (tasks/_specs/*.py), so no expected value is typed by hand.

A spec is a dict. The builder writes, for each task:
    tasks/<id>/task.json, PROMPT.md, rubric.md
    tasks/<id>/workspace/<module>.py (stub) and workspace/tests/test_<module>.py (visible tests)
    tasks/<id>/hidden_tests/test_<module>_hidden.py
    tasks/<id>/scoring_tests/test_<module>_scoring.py + _oracle_<id>.py (copy of the reference)
    tasks/<id>/reference/<module>.py and mutants/<name>/<module>.py

Scenarios are function bodies ending with `return ...`. Visible and hidden tests get LITERAL
expected values, computed here by running the reference. Scoring tests compare the agent's
module with the oracle (the reference) on fixed scenarios plus random ones from the spec's
`gen(rng)`, outcome by outcome (value, or exception type). For refactoring tasks the oracle is
the legacy code itself and a structural proxy of readability is added.

    python -m src.build_tasks            # (re)build every spec'd task
"""

from __future__ import annotations

import importlib.util
import json
import random
import textwrap
import types
from pathlib import Path

from src.config import ROOT

SPECS_DIR = ROOT / "tasks" / "_specs"
TASKS_DIR = ROOT / "tasks"


# --- running scenarios ------------------------------------------------------------

def T(fn, *args, **kwargs):
    """Outcome of a call: ("ok", value) or ("err", exception type name)."""
    try:
        return ("ok", fn(*args, **kwargs))
    except Exception as error:  # noqa: BLE001 - the type name is the outcome
        return ("err", type(error).__name__)


def load_module(name: str, source: str) -> types.ModuleType:
    module = types.ModuleType(name)
    exec(compile(source, f"<{name}>", "exec"), module.__dict__)
    return module


def run_body(body: str, module: types.ModuleType):
    namespace = {k: v for k, v in vars(module).items() if not k.startswith("__")}
    namespace["T"] = T
    exec("def _scenario():\n" + textwrap.indent(textwrap.dedent(body).strip(), "    "), namespace)
    return T(namespace["_scenario"])


# --- writing test files -----------------------------------------------------------

def literal(value) -> str:
    text = repr(value)
    if eval(text) != value:  # noqa: S307 - our own values
        raise ValueError(f"not a literal: {text}")
    return text


def test_method(name: str, body: str, outcome) -> str:
    inner = textwrap.indent(textwrap.dedent(body).strip(), " " * 12)
    head = f"    def test_{name}(self):\n        def scenario():\n{inner}\n"
    kind, value = outcome
    if kind == "err":
        return head + f"        with self.assertRaises({value}):\n            scenario()\n"
    return head + f"        self.assertEqual(scenario(), {literal(value)})\n"


def test_file(spec: dict, cases: list, ref: types.ModuleType, cls: str, overrides: dict | None = None) -> str:
    lines = ["import unittest", "", f"from {spec['module']} import {', '.join(spec['names'])}", "", "",
             f"class {cls}(unittest.TestCase):"]
    methods = []
    for name, body in cases:
        outcome = run_body(body, ref)
        if outcome[0] == "err" and outcome[1] not in ("ValueError", "KeyError", "TypeError", "RuntimeError",
                                                       "IndexError", "ZeroDivisionError"):
            raise ValueError(f"{spec['id']} {name}: unexpected exception {outcome[1]}")
        if overrides and name in overrides:
            outcome = ("ok", overrides[name])
        methods.append(test_method(name, body, outcome))
    return "\n".join(lines) + "\n" + "\n".join(methods)


SCORING_TEMPLATE = '''"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import {module} as agent
import _oracle_{oid} as oracle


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
        return {{k: norm(v) for k, v in value.items()}}
    return value


def run(body, module):
    namespace = {{k: v for k, v in vars(module).items() if not k.startswith("__")}}
    namespace["T"] = T
    exec("def _scenario():\\n" + textwrap.indent(textwrap.dedent(body).strip(), "    "), namespace)
    return norm(T(namespace["_scenario"]))


FIXED = {fixed}

{gen}

class TestAgainstOracle(unittest.TestCase):
    def test_fixed_scenarios(self):
        for body in FIXED:
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)

    def test_random_scenarios(self):
        rng = random.Random({seed})
        for _ in range({n_random}):
            body = gen(rng)
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)
'''

STRUCTURE_TEMPLATE = '''

import ast
from pathlib import Path


class TestStructureProxy(unittest.TestCase):
    """Proxy of readability only: the blind human rating stays the reference."""

    @classmethod
    def setUpClass(cls):
        cls.source = Path("{module}.py").read_text(encoding="utf-8")
        cls.functions = [n for n in ast.walk(ast.parse(cls.source))
                         if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]

    def test_split_into_functions(self):
        self.assertGreaterEqual(len(self.functions), {min_functions})

    def test_short_functions(self):
        for f in self.functions:
            self.assertLessEqual(f.end_lineno - f.lineno + 1, {max_lines}, msg=f.name)

    def test_docstrings(self):
        for f in self.functions:
            self.assertIsNotNone(ast.get_docstring(f), msg=f.name)

    def test_shallow_nesting(self):
        blocks = (ast.If, ast.For, ast.While, ast.With, ast.Try)

        def depth(node, level=0):
            inner = [depth(c, level + isinstance(c, blocks)) for c in ast.iter_child_nodes(node)]
            return max([level, *inner])

        for f in self.functions:
            self.assertLessEqual(depth(f), {max_depth}, msg=f.name)

    def test_magic_values_written_once(self):
        for token in {once}:
            self.assertLessEqual(self.source.count(token), 1, msg=token)
'''


def build(spec: dict) -> None:
    oid = spec["id"]
    folder = TASKS_DIR / oid
    module = spec["module"]
    oracle_source = spec.get("oracle", spec["reference"])
    ref = load_module("reference", spec["reference"])
    oracle = load_module("oracle", oracle_source)

    def write(rel: str, text: str) -> None:
        path = folder / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text).lstrip("\n") if rel.endswith(".md") else text, encoding="utf-8")

    overrides = spec.get("visible_overrides", {})
    write("task.json", json.dumps({
        "id": oid, "type": spec["type"], "title": spec["title"], "why_this_type": spec["why"],
        "visible_expected_failures": [f"test_{name}" for name in overrides],
        "human_rating": spec.get("structure") is not None, "generated_by": "src/build_tasks.py",
    }, indent=2) + "\n")
    write("PROMPT.md", spec["prompt"].strip() + "\n")
    write("rubric.md", spec["rubric"].strip() + "\n")
    write(f"workspace/{module}.py", textwrap.dedent(spec["stub"]).lstrip("\n"))
    write("workspace/tests/__init__.py", "")
    # expected values come from the oracle: the legacy code for refactorings, the reference otherwise
    write(f"workspace/tests/test_{module}.py", test_file(spec, spec["visible"], oracle, "TestVisible", overrides))
    write(f"hidden_tests/test_{module}_hidden.py", test_file(spec, spec["hidden"], oracle, "TestHidden"))
    write(f"reference/{module}.py", textwrap.dedent(spec["reference"]).lstrip("\n"))
    write(f"scoring_tests/_oracle_{oid}.py", textwrap.dedent(oracle_source).lstrip("\n"))

    gen_source = textwrap.dedent(spec["gen"]).strip() + "\n"
    namespace: dict = {}
    exec(gen_source, namespace)
    rng = random.Random(0)
    for _ in range(50):  # every generated scenario must run on the oracle
        run_body(namespace["gen"](rng), oracle)
    fixed = [textwrap.dedent(b).strip() for _, b in spec["visible"] + spec["hidden"]] + \
            [textwrap.dedent(b).strip() for b in spec.get("fixed", [])]
    scoring = SCORING_TEMPLATE.format(module=module, oid=oid, fixed="[\n" + "".join(
        f"    {literal(b)},\n" for b in fixed) + "]", gen=gen_source, seed=spec.get("seed", 1234),
        n_random=spec.get("n_random", 400))
    if spec.get("structure") is not None:
        s = {"min_functions": 4, "max_lines": 25, "max_depth": 3, "once": [], **spec["structure"]}
        scoring += STRUCTURE_TEMPLATE.format(module=module, **s)
    write(f"scoring_tests/test_{module}_scoring.py", scoring)

    for name, edits in spec.get("mutants", {}).items():
        source = textwrap.dedent(spec["reference"]).lstrip("\n")
        for old, new in edits:
            if source.count(old) != 1:
                raise ValueError(f"{oid} mutant {name}: {old!r} found {source.count(old)} times")
            source = source.replace(old, new)
        write(f"mutants/{name}/{module}.py", source)
    print(f"built {oid:<28} visible {len(spec['visible'])}  hidden {len(spec['hidden'])}  "
          f"fixed {len(fixed)}  random {spec.get('n_random', 400)}  mutants {len(spec.get('mutants', {}))}")


def load_specs() -> list[dict]:
    specs = []
    for path in sorted(SPECS_DIR.glob("*.py")):
        spec_module = importlib.util.module_from_spec(importlib.util.spec_from_file_location(path.stem, path))
        spec_module.__spec__.loader.exec_module(spec_module)
        specs.extend(spec_module.SPECS)
    return specs


def main() -> None:
    specs = load_specs()
    ids = [s["id"] for s in specs]
    assert len(ids) == len(set(ids)), "duplicate task id"
    for spec in specs:
        build(spec)
    print(f"{len(specs)} tasks built")


if __name__ == "__main__":
    main()
