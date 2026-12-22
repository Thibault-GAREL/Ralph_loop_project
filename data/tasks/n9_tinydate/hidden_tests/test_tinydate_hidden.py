import unittest

from tinydate import parse, weekday, add_days, days_between, add_months, iso_week, format, month_calendar


class TestHidden(unittest.TestCase):
    def test_step1_leap_2000(self):
        def scenario():
            return parse('2000-02-29')
        self.assertEqual(scenario(), (2000, 2, 29))

    def test_step1_year_zero(self):
        def scenario():
            parse('0000-01-01')
        with self.assertRaises(ValueError):
            scenario()

    def test_step1_day_31_in_april(self):
        def scenario():
            parse('2023-04-31')
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_last_day(self):
        def scenario():
            return weekday((9999, 12, 31))
        self.assertEqual(scenario(), 4)

    def test_step2_bool_in_tuple(self):
        def scenario():
            weekday((2024, True, 1))
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_list_not_tuple(self):
        def scenario():
            weekday([2024, 1, 1])
        with self.assertRaises(ValueError):
            scenario()

    def test_step3_big_jump(self):
        def scenario():
            return add_days((1, 1, 1), 1000000)
        self.assertEqual(scenario(), (2738, 11, 29))

    def test_step3_bool_days(self):
        def scenario():
            add_days((2024, 1, 1), True)
        with self.assertRaises(ValueError):
            scenario()

    def test_step4_whole_range(self):
        def scenario():
            return days_between((1, 1, 1), (9999, 12, 31))
        self.assertEqual(scenario(), 3652058)

    def test_step4_century(self):
        def scenario():
            return days_between((1900, 2, 28), (1900, 3, 1))
        self.assertEqual(scenario(), 1)

    def test_step5_many_months(self):
        def scenario():
            return add_months((2024, 5, 31), 21)
        self.assertEqual(scenario(), (2026, 2, 28))

    def test_step5_too_early(self):
        def scenario():
            add_months((1, 3, 1), -3)
        with self.assertRaises(ValueError):
            scenario()

    def test_step6_week_53(self):
        def scenario():
            return iso_week((2020, 12, 31))
        self.assertEqual(scenario(), (2020, 53, 4))

    def test_step6_year_one(self):
        def scenario():
            return iso_week((1, 1, 1))
        self.assertEqual(scenario(), (1, 1, 1))

    def test_step7_iso_directives(self):
        def scenario():
            return format((2021, 1, 3), '%G-W%V-%u')
        self.assertEqual(scenario(), '2020-W53-7')

    def test_step7_trailing_percent(self):
        def scenario():
            format((2024, 1, 1), 'x%')
        with self.assertRaises(ValueError):
            scenario()

    def test_step8_six_weeks(self):
        def scenario():
            return month_calendar(2024, 9)
        self.assertEqual(scenario(), [[0, 0, 0, 0, 0, 0, 1], [2, 3, 4, 5, 6, 7, 8], [9, 10, 11, 12, 13, 14, 15], [16, 17, 18, 19, 20, 21, 22], [23, 24, 25, 26, 27, 28, 29], [30, 0, 0, 0, 0, 0, 0]])

    def test_step8_first_month(self):
        def scenario():
            return month_calendar(1, 1)
        self.assertEqual(scenario(), [[1, 2, 3, 4, 5, 6, 7], [8, 9, 10, 11, 12, 13, 14], [15, 16, 17, 18, 19, 20, 21], [22, 23, 24, 25, 26, 27, 28], [29, 30, 31, 0, 0, 0, 0]])
