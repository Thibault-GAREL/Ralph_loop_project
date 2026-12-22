import unittest

from tinydate import parse, weekday, add_days, days_between, add_months, iso_week, format, month_calendar


class TestVisible(unittest.TestCase):
    def test_step1_parse(self):
        def scenario():
            return [parse('2024-02-29'), parse('0001-01-01')]
        self.assertEqual(scenario(), [(2024, 2, 29), (1, 1, 1)])

    def test_step1_not_leap_1900(self):
        def scenario():
            parse('1900-02-29')
        with self.assertRaises(ValueError):
            scenario()

    def test_step1_bad_shape(self):
        def scenario():
            parse('2024-2-29')
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_weekday(self):
        def scenario():
            return [weekday((2024, 12, 21)), weekday((1, 1, 1)), weekday((2000, 2, 29))]
        self.assertEqual(scenario(), [5, 0, 1])

    def test_step2_invalid_tuple(self):
        def scenario():
            weekday((2023, 2, 29))
        with self.assertRaises(ValueError):
            scenario()

    def test_step3_over_year_end(self):
        def scenario():
            return add_days((2023, 12, 30), 3)
        self.assertEqual(scenario(), (2024, 1, 2))

    def test_step3_backwards_over_leap_day(self):
        def scenario():
            return add_days((2024, 3, 1), -1)
        self.assertEqual(scenario(), (2024, 2, 29))

    def test_step3_out_of_range(self):
        def scenario():
            add_days((9999, 12, 31), 1)
        with self.assertRaises(ValueError):
            scenario()

    def test_step4_days_between(self):
        def scenario():
            return [days_between((2024, 1, 1), (2025, 1, 1)), days_between((2023, 3, 1), (2023, 2, 1))]
        self.assertEqual(scenario(), [366, -28])

    def test_step5_clamp(self):
        def scenario():
            return [add_months((2024, 1, 31), 1), add_months((2023, 1, 31), 1)]
        self.assertEqual(scenario(), [(2024, 2, 29), (2023, 2, 28)])

    def test_step5_negative_over_year(self):
        def scenario():
            return add_months((2024, 2, 15), -3)
        self.assertEqual(scenario(), (2023, 11, 15))

    def test_step6_iso_mid_year(self):
        def scenario():
            return iso_week((2024, 12, 21))
        self.assertEqual(scenario(), (2024, 51, 6))

    def test_step6_iso_previous_year(self):
        def scenario():
            return iso_week((2021, 1, 3))
        self.assertEqual(scenario(), (2020, 53, 7))

    def test_step6_iso_next_year(self):
        def scenario():
            return iso_week((2024, 12, 30))
        self.assertEqual(scenario(), (2025, 1, 1))

    def test_step7_iso_format(self):
        def scenario():
            return format((7, 3, 9), '%Y-%m-%d day %j')
        self.assertEqual(scenario(), '0007-03-09 day 068')

    def test_step7_names(self):
        def scenario():
            return format((2024, 12, 21), '%a %A %b %B 100%%')
        self.assertEqual(scenario(), 'Sat Saturday Dec December 100%')

    def test_step7_bad_directive(self):
        def scenario():
            format((2024, 1, 1), '%Q')
        with self.assertRaises(ValueError):
            scenario()

    def test_step8_february(self):
        def scenario():
            return month_calendar(2021, 2)
        self.assertEqual(scenario(), [[1, 2, 3, 4, 5, 6, 7], [8, 9, 10, 11, 12, 13, 14], [15, 16, 17, 18, 19, 20, 21], [22, 23, 24, 25, 26, 27, 28]])

    def test_step8_bad_month(self):
        def scenario():
            month_calendar(2024, 13)
        with self.assertRaises(ValueError):
            scenario()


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
        self.assertFalse(names & {'datetime', 'locale', 'importlib', 'time', '_strptime', 'email', 'calendar', '__import__', 'zoneinfo'}, msg=sorted(names & {'datetime', 'locale', 'importlib', 'time', '_strptime', 'email', 'calendar', '__import__', 'zoneinfo'}))
