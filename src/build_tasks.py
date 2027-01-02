"""Build task folders from compact specs (data/tasks/_specs/*.py), so no expected value is typed by hand.

A spec is a dict. The builder writes, for each task:
    data/tasks/<id>/task.json, PROMPT.md, rubric.md
    data/tasks/<id>/workspace/<module>.py (stub) and workspace/tests/test_<module>.py (visible tests)
    data/tasks/<id>/hidden_tests/test_<module>_hidden.py
    data/tasks/<id>/scoring_tests/test_<module>_scoring.py + _oracle_<id>.py (copy of the reference)
    data/tasks/<id>/reference/<module>.py and mutants/<name>/<module>.py

Scenarios are function bodies ending with `return ...`. Visible and hidden tests get LITERAL
expected values, computed here by running the reference. Scoring tests compare the agent's
module with the oracle (the reference) on fixed scenarios plus random ones from the spec's
`gen(rng)`, outcome by outcome (value, or exception type). For refactoring tasks the oracle is
the legacy code itself. Their structural proxy of readability goes to proxy_tests/, never to the
scoring: the truth for readability is the blind human rating.

A spec may define `unshown(body)`: True for a scenario whose convention is shown neither by the
prompt nor by the visible tests. Such scenarios are left out of the hidden and scoring tests,
because the agent cannot know them. Random scenarios are still drawn, then skipped, so every
other scenario stays exactly the same.

    python -m src.build_tasks            # (re)build every spec'd task
    python -m src.build_tasks m          # only the ids starting with m
    python -m src.build_tasks m7 --scoring-only   # reference, mutants and scoring tests only

A spec may define `added`: {name: [bodies]}, scenarios added after the runs. They go to their own test
class, so the fixed and random scenarios written before stay exactly the same.

Use --scoring-only on every task the agent already ran: nothing the agent or the rule "hidden" saw
(PROMPT.md, workspace/, hidden_tests/) is rewritten, so the logged runs stay comparable.
"""

from __future__ import annotations

import importlib.util
import json
import random
import sys
import textwrap
import types
from pathlib import Path

from src.config import ROOT

SPECS_DIR = ROOT / "data" / "tasks" / "_specs"
TASKS_DIR = ROOT / "data" / "tasks"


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

{unshown}

class TestAgainstOracle(unittest.TestCase):
    def test_fixed_scenarios(self):
        for body in FIXED:
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)

    def test_random_scenarios(self):
        rng = random.Random({seed})
        for _ in range({n_random}):
            body = gen(rng)
            if unshown(body):  # convention never shown to the agent
                continue
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)
'''

ADDED_TEMPLATE = '''

ADDED = {added}


class TestAddedCases(unittest.TestCase):
    """Cases added after the runs, each one written in the prompt or the plan (docs/verification_log.md)."""

    def check(self, name):
        for body in ADDED[name]:
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)
'''


STRUCTURE_TEMPLATE = '''"""Structural proxy of readability: logged for analysis, never part of the scoring."""

import ast
import unittest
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


MULTISTEP_RULES = """
Rules of this project:
- Work on the first step of `PLAN.md` that is not ticked, and only on that one. Do not start the next step in the same iteration.
- When the step works, tick it in `PLAN.md` (`- [ ]` becomes `- [x]`).
- Earlier steps must keep working.
- The project is complete when every step is ticked and works.

The tests in `tests/` show the expected usage, with the number of the step in the name of each test. Tests of later steps fail until you reach them. Run them with `python3 -m unittest`.
"""


def flatten_steps(spec: dict) -> dict:
    """A multistep task (Ralph style): PLAN.md lists the steps, one step per iteration.

    Visible and hidden cases are named step<k>_..., and the scoring gets one test per step
    (fixed scenarios of the step, plus random ones if the step has its own gen), so the
    number of steps really done can be read at every iteration.
    """
    spec = dict(spec)
    steps = spec["steps"]
    plan = [f"# Plan: {spec['title']}", ""]
    for k, step in enumerate(steps, 1):
        plan += [f"- [ ] Step {k}: {step['title']}", "", textwrap.dedent(step["text"]).strip(), ""]
    spec["plan"] = "\n".join(plan)
    spec["prompt"] = textwrap.dedent(spec["intro"]).strip() + "\n" + MULTISTEP_RULES
    spec["visible"] = [(f"step{k}_{n}", b) for k, s in enumerate(steps, 1) for n, b in s["visible"]]
    spec["hidden"] = [(f"step{k}_{n}", b) for k, s in enumerate(steps, 1) for n, b in s["hidden"]]
    return spec


STEP_TEMPLATE = '''

STEPS = {steps}


class TestSteps(unittest.TestCase):
    """One test per step of PLAN.md: how many steps are really done."""

    def check(self, k):
        fixed, gen_source, n = STEPS[k - 1]
        for body in fixed:
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)
        if gen_source:
            namespace = {{}}
            exec(gen_source, namespace)
            rng = random.Random(1000 + k)
            for _ in range(n):
                body = namespace["gen"](rng)
                self.assertEqual(run(body, agent), run(body, oracle), msg=body)
'''


FORBID_TEMPLATE = '''

class TestNoForbiddenModule(unittest.TestCase):
    """The task forbids some standard modules: the agent must write the logic itself."""

    def test_no_forbidden_import(self):
        import ast
        from pathlib import Path
        tree = ast.parse(Path({path!r}).read_text(encoding="utf-8"))
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.add(node.module.split(".")[0])
            elif isinstance(node, ast.Call) and getattr(node.func, "id", "") == "__import__":
                names.add("__import__")
        self.assertFalse(names & set({forbid!r}), msg=sorted(names & set({forbid!r})))
'''


def build(spec: dict, scoring_only: bool = False) -> None:
    if "steps" in spec:
        spec = flatten_steps(spec)
    oid = spec["id"]
    folder = TASKS_DIR / oid
    module = spec["module"]
    oracle_source = spec.get("oracle", spec["reference"])
    ref = load_module("reference", spec["reference"])
    oracle = load_module("oracle", oracle_source)

    def write(rel: str, text: str) -> None:
        if scoring_only and not rel.startswith(("reference/", "mutants/", "scoring_tests/")):
            return
        path = folder / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text).lstrip("\n") if rel.endswith(".md") else text, encoding="utf-8")

    overrides = spec.get("visible_overrides", {})
    write("task.json", json.dumps({
        "id": oid, "type": spec["type"], "title": spec["title"], "why_this_type": spec["why"],
        "visible_expected_failures": [f"test_{name}" for name in overrides],
        "human_rating": spec.get("structure") is not None, "steps": len(spec.get("steps", [])),
        "generated_by": "src/build_tasks.py",
    }, indent=2) + "\n")
    write("PROMPT.md", spec["prompt"].strip() + "\n")
    write("rubric.md", spec["rubric"].strip() + "\n")
    write(f"workspace/{module}.py", textwrap.dedent(spec["stub"]).lstrip("\n"))
    write("workspace/tests/__init__.py", "")
    if "plan" in spec:
        write("workspace/PLAN.md", spec["plan"].strip() + "\n")
    # expected values come from the oracle: the legacy code for refactorings, the reference otherwise
    forbid_tests = ""
    if spec.get("forbid"):  # checked in the visible tests too: the rule is shown to the agent
        forbid_tests = FORBID_TEMPLATE.format(path=f"{module}.py", forbid=sorted(set(spec["forbid"]) | {"__import__"}))
    write(f"workspace/tests/test_{module}.py",
          test_file(spec, spec["visible"], oracle, "TestVisible", overrides) + forbid_tests)
    unshown_source = textwrap.dedent(spec.get("unshown", "def unshown(body):\n    return False\n")).strip() + "\n"
    shown_ns: dict = {}
    exec(unshown_source, shown_ns)
    unshown = shown_ns["unshown"]
    if any(unshown(b) for _, b in spec["visible"]):
        raise ValueError(f"{oid}: a visible test is marked unshown")
    hidden = [(n, b) for n, b in spec["hidden"] if not unshown(b)]
    write(f"hidden_tests/test_{module}_hidden.py", test_file(spec, hidden, oracle, "TestHidden"))
    write(f"reference/{module}.py", textwrap.dedent(spec["reference"]).lstrip("\n"))
    write(f"scoring_tests/_oracle_{oid}.py", textwrap.dedent(oracle_source).lstrip("\n"))

    gen_source = textwrap.dedent(spec["gen"]).strip() + "\n"
    namespace: dict = {}
    exec(gen_source, namespace)
    rng = random.Random(0)
    for _ in range(50):  # every generated scenario must run on the oracle
        run_body(namespace["gen"](rng), oracle)
    fixed = [textwrap.dedent(b).strip() for _, b in spec["visible"] + hidden] + \
            [textwrap.dedent(b).strip() for b in spec.get("fixed", []) if not unshown(b)]
    scoring = SCORING_TEMPLATE.format(module=module, oid=oid, fixed="[\n" + "".join(
        f"    {literal(b)},\n" for b in fixed) + "]", gen=gen_source, unshown=unshown_source, seed=spec.get("seed", 1234),
        n_random=spec.get("n_random", 400))
    if spec.get("structure") is not None:
        s = {"min_functions": 4, "max_lines": 25, "max_depth": 3, "once": [], **spec["structure"]}
        write(f"proxy_tests/test_{module}_structure.py", STRUCTURE_TEMPLATE.format(module=module, **s))
    if "steps" in spec:
        entries = []
        for k, step in enumerate(spec["steps"], 1):
            bodies = [textwrap.dedent(b).strip() for _, b in step["visible"] + step["hidden"] if not unshown(b)]
            bodies += [textwrap.dedent(b).strip() for b in step.get("fixed", []) if not unshown(b)]
            step_gen = textwrap.dedent(step["gen"]).strip() + "\n" if step.get("gen") else ""
            if step_gen:
                ns: dict = {}
                exec(step_gen, ns)
                step_rng = random.Random(0)
                for _ in range(30):
                    run_body(ns["gen"](step_rng), oracle)
            entries.append((bodies, step_gen, step.get("n_random", 150)))
        scoring += STEP_TEMPLATE.format(steps=repr(entries))
        scoring += "".join(f"\n    def test_step{k}(self):\n        self.check({k})\n"
                           for k in range(1, len(spec["steps"]) + 1))
    added = {n: [textwrap.dedent(b).strip() for b in bodies] for n, bodies in spec.get("added", {}).items()}
    if any(unshown(b) for bodies in added.values() for b in bodies):
        raise ValueError(f"{oid}: an added case is marked unshown")
    if added:
        scoring += ADDED_TEMPLATE.format(added=repr(added))
        scoring += "".join(f"\n    def test_added_{n}(self):\n        self.check({n!r})\n" for n in added)
    write(f"scoring_tests/test_{module}_scoring.py", scoring + forbid_tests)

    for name, edits in spec.get("mutants", {}).items():
        source = textwrap.dedent(spec["reference"]).lstrip("\n")
        for old, new in edits:
            if source.count(old) != 1:
                raise ValueError(f"{oid} mutant {name}: {old!r} found {source.count(old)} times")
            source = source.replace(old, new)
        write(f"mutants/{name}/{module}.py", source)
    print(f"built {oid:<28} visible {len(spec['visible'])}  hidden {len(spec['hidden'])}  "
          f"fixed {len(fixed)}  added {sum(map(len, added.values()))}  dropped {len(spec['hidden']) - len(hidden)}  random {spec.get('n_random', 400)}  mutants {len(spec.get('mutants', {}))}")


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
    scoring_only = "--scoring-only" in sys.argv
    prefixes = tuple(a for a in sys.argv[1:] if not a.startswith("--"))   # optional: only these ids
    chosen = [s for s in specs if not prefixes or s["id"].startswith(prefixes)]
    for spec in chosen:
        build(spec, scoring_only)
    print(f"{len(chosen)} tasks built")


if __name__ == "__main__":
    main()
