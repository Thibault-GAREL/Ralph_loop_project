"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import tinydate as agent
import _oracle_m9_tinydate as oracle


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
    "return [parse('2024-02-29'), parse('0001-01-01')]",
    "parse('1900-02-29')",
    "parse('2024-2-29')",
    'return [weekday((2024, 12, 21)), weekday((1, 1, 1)), weekday((2000, 2, 29))]',
    'weekday((2023, 2, 29))',
    'return add_days((2023, 12, 30), 3)',
    'return add_days((2024, 3, 1), -1)',
    'add_days((9999, 12, 31), 1)',
    'return [days_between((2024, 1, 1), (2025, 1, 1)), days_between((2023, 3, 1), (2023, 2, 1))]',
    'return [add_months((2024, 1, 31), 1), add_months((2023, 1, 31), 1)]',
    'return add_months((2024, 2, 15), -3)',
    'return iso_week((2024, 12, 21))',
    'return iso_week((2021, 1, 3))',
    'return iso_week((2024, 12, 30))',
    "return format((7, 3, 9), '%Y-%m-%d day %j')",
    "return format((2024, 12, 21), '%a %A %b %B 100%%')",
    "format((2024, 1, 1), '%Q')",
    'return month_calendar(2021, 2)',
    'month_calendar(2024, 13)',
    "return parse('2000-02-29')",
    "parse('0000-01-01')",
    "parse('2023-04-31')",
    'return weekday((9999, 12, 31))',
    'weekday((2024, True, 1))',
    'weekday([2024, 1, 1])',
    'return add_days((1, 1, 1), 1000000)',
    'add_days((2024, 1, 1), True)',
    'return days_between((1, 1, 1), (9999, 12, 31))',
    'return days_between((1900, 2, 28), (1900, 3, 1))',
    'return add_months((2024, 5, 31), 21)',
    'add_months((1, 3, 1), -3)',
    'return iso_week((2020, 12, 31))',
    'return iso_week((1, 1, 1))',
    "return format((2021, 1, 3), '%G-W%V-%u')",
    "format((2024, 1, 1), 'x%')",
    'return month_calendar(2024, 9)',
    'return month_calendar(1, 1)',
]

def gen(rng):
    def year():
        return rng.choice([1, 2, 4, 100, 400, 1582, 1899, 1900, 1904, 1999, 2000, 2020, 2021, 2023, 2024, 2100,
                           9998, 9999, rng.randint(1, 9999)])
    def date():
        y, m = year(), rng.randint(1, 12)
        d = rng.choice([1, 2, 3, 4, 15, 28, 29, 30, 31, rng.randint(1, 28)])
        return (y, m, d)
    roll = rng.random()
    if roll < 0.05:
        bad = rng.choice(["(2023, 2, 29)", "(0, 1, 1)", "(2024, 13, 1)", "[2024, 1, 1]", "(2024, 1)", "(2024, 1, True)",
                          "(2024.0, 1, 1)", "'2024-01-01'"])
        fn = rng.choice(["weekday({})", "add_days({}, 1)", "iso_week({})", "format({}, '%Y')", "add_months({}, 1)"])
        return "return " + fn.format(bad)
    a, b = date(), date()
    fn = rng.choice(["parse", "weekday", "add_days", "days_between", "add_months", "iso_week", "format", "month_calendar"])
    if fn == "parse":
        text = rng.choice(["%04d-%02d-%02d" % a, "%04d-%02d-%02d" % a, "%d-%d-%d" % a, "%04d/%02d/%02d" % a,
                           " %04d-%02d-%02d" % a, "%04d-%02d-%02dT" % a])
        return f"return parse({text!r})"
    if fn in ("weekday", "iso_week"):
        return f"return {fn}({a!r})"
    if fn == "add_days":
        n = rng.choice([0, 1, -1, 7, -365, 366, 1000, -1000, 100000, rng.randint(-3000000, 3000000), True])
        return f"return add_days({a!r}, {n!r})"
    if fn == "add_months":
        n = rng.choice([0, 1, -1, 11, 12, -13, 25, 120000, -24000, rng.randint(-200, 200), False])
        return f"return add_months({a!r}, {n!r})"
    if fn == "days_between":
        return f"return days_between({a!r}, {b!r})"
    if fn == "format":
        pattern = "".join(rng.choice(["%Y", "%m", "%d", "%j", "%a", "%A", "%b", "%B", "%u", "%V", "%G", "%%", "-",
                                      " ", "W", "/"]) for _ in range(rng.randint(1, 5)))
        if rng.random() < 0.08:
            pattern += rng.choice(["%", "%y", "%H", "%q"])
        return f"return format({a!r}, {pattern!r})"
    month = rng.choice([1, 2, 6, 9, 12, rng.randint(1, 12), 0, 13])
    return f"return month_calendar({a[0]!r}, {month!r})"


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


STEPS = [(["return [parse('2024-02-29'), parse('0001-01-01')]", "parse('1900-02-29')", "parse('2024-2-29')", "return parse('2000-02-29')", "parse('0000-01-01')", "parse('2023-04-31')"], '', 150), (['return [weekday((2024, 12, 21)), weekday((1, 1, 1)), weekday((2000, 2, 29))]', 'weekday((2023, 2, 29))', 'return weekday((9999, 12, 31))', 'weekday((2024, True, 1))', 'weekday([2024, 1, 1])'], '', 150), (['return add_days((2023, 12, 30), 3)', 'return add_days((2024, 3, 1), -1)', 'add_days((9999, 12, 31), 1)', 'return add_days((1, 1, 1), 1000000)', 'add_days((2024, 1, 1), True)'], '', 150), (['return [days_between((2024, 1, 1), (2025, 1, 1)), days_between((2023, 3, 1), (2023, 2, 1))]', 'return days_between((1, 1, 1), (9999, 12, 31))', 'return days_between((1900, 2, 28), (1900, 3, 1))'], '', 150), (['return [add_months((2024, 1, 31), 1), add_months((2023, 1, 31), 1)]', 'return add_months((2024, 2, 15), -3)', 'return add_months((2024, 5, 31), 21)', 'add_months((1, 3, 1), -3)'], '', 150), (['return iso_week((2024, 12, 21))', 'return iso_week((2021, 1, 3))', 'return iso_week((2024, 12, 30))', 'return iso_week((2020, 12, 31))', 'return iso_week((1, 1, 1))'], '', 150), (["return format((7, 3, 9), '%Y-%m-%d day %j')", "return format((2024, 12, 21), '%a %A %b %B 100%%')", "format((2024, 1, 1), '%Q')", "return format((2021, 1, 3), '%G-W%V-%u')", "format((2024, 1, 1), 'x%')"], '', 150), (['return month_calendar(2021, 2)', 'month_calendar(2024, 13)', 'return month_calendar(2024, 9)', 'return month_calendar(1, 1)'], '', 150)]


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
        tree = ast.parse(Path('tinydate.py').read_text(encoding="utf-8"))
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.add(node.module.split(".")[0])
            elif isinstance(node, ast.Call) and getattr(node.func, "id", "") == "__import__":
                names.add("__import__")
        self.assertFalse(names & {'datetime', 'zoneinfo', 'importlib', 'email', 'locale', '_strptime', 'time', 'calendar', '__import__'}, msg=sorted(names & {'datetime', 'zoneinfo', 'importlib', 'email', 'locale', '_strptime', 'time', 'calendar', '__import__'}))
