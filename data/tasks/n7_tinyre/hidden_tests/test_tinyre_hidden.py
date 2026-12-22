import unittest

from tinyre import match, search


class TestHidden(unittest.TestCase):
    def test_step1_empty(self):
        def scenario():
            return [match('', ''), match('', 'a')]
        self.assertEqual(scenario(), [True, False])

    def test_step1_escaped_star(self):
        def scenario():
            return match('a\\*', 'a*')
        self.assertEqual(scenario(), True)

    def test_step2_dot_star(self):
        def scenario():
            return match('a.*b', 'axxb')
        self.assertEqual(scenario(), True)

    def test_step2_backtracking(self):
        def scenario():
            return [match('a*a*b', 'aab'), match('a*ab', 'aaab')]
        self.assertEqual(scenario(), [True, True])

    def test_step3_escaped_dash(self):
        def scenario():
            return [match('[\\-a]', '-'), match('[a^]', '^')]
        self.assertEqual(scenario(), [True, True])

    def test_step3_underscore_is_word(self):
        def scenario():
            return [match('\\W', '_'), match('[\\d_]+', '1_2')]
        self.assertEqual(scenario(), [False, True])

    def test_step4_needs_backtracking(self):
        def scenario():
            return match('(a|ab)(c|bcd)', 'abcd')
        self.assertEqual(scenario(), True)

    def test_step4_star_of_group(self):
        def scenario():
            return [match('x(y|zz)*z', 'xyzzyz'), match('(a|b)*c', 'abbac')]
        self.assertEqual(scenario(), [True, True])

    def test_step5_zero_or_one(self):
        def scenario():
            return match('a{0,1}b', 'b')
        self.assertEqual(scenario(), True)

    def test_step5_class_count(self):
        def scenario():
            return [match('[ab]{2}', 'ba'), match('[ab]{2}', 'bab')]
        self.assertEqual(scenario(), [True, False])

    def test_step6_empty_pattern(self):
        def scenario():
            return search('', 'abc')
        self.assertEqual(scenario(), (0, 0))

    def test_step6_priority_not_longest(self):
        def scenario():
            return [search('(a|ab)c', 'xabc'), search('a*', 'baa')]
        self.assertEqual(scenario(), [(1, 4), (0, 0)])

    def test_step7_anchor_in_group(self):
        def scenario():
            return search('(^a|b)', 'ba')
        self.assertEqual(scenario(), (0, 1))

    def test_step7_anchor_in_alternative(self):
        def scenario():
            return search('a$|b', 'ab')
        self.assertEqual(scenario(), (1, 2))

    def test_step8_empty_class(self):
        def scenario():
            search('[]', 'x')
        with self.assertRaises(ValueError):
            scenario()

    def test_step8_double_quantifier(self):
        def scenario():
            match('a**', 'a')
        with self.assertRaises(ValueError):
            scenario()

    def test_step8_unknown_escape(self):
        def scenario():
            match('\\q', 'q')
        with self.assertRaises(ValueError):
            scenario()

    def test_step8_lonely_brace(self):
        def scenario():
            match('a}', 'a}')
        with self.assertRaises(ValueError):
            scenario()

    def test_step8_reversed_range(self):
        def scenario():
            match('[b-a]', 'a')
        with self.assertRaises(ValueError):
            scenario()

    def test_step8_trailing_backslash(self):
        def scenario():
            match('a\\', 'a')
        with self.assertRaises(ValueError):
            scenario()

    def test_step8_open_brace_not_count(self):
        def scenario():
            match('a{x}', 'a{x}')
        with self.assertRaises(ValueError):
            scenario()
