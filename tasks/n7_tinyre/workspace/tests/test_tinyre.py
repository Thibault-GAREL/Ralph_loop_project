import unittest

from tinyre import match, search


class TestVisible(unittest.TestCase):
    def test_step1_literal(self):
        def scenario():
            return [match('abc', 'abc'), match('ab', 'abc')]
        self.assertEqual(scenario(), [True, False])

    def test_step1_dot(self):
        def scenario():
            return [match('a.c', 'abc'), match('a.c', 'ac')]
        self.assertEqual(scenario(), [True, False])

    def test_step1_escaped_dot(self):
        def scenario():
            return [match('a\\.c', 'a.c'), match('a\\.c', 'abc')]
        self.assertEqual(scenario(), [True, False])

    def test_step2_star(self):
        def scenario():
            return [match('ab*c', 'ac'), match('ab*c', 'abbbc')]
        self.assertEqual(scenario(), [True, True])

    def test_step2_plus(self):
        def scenario():
            return [match('ab+c', 'ac'), match('ab+c', 'abc')]
        self.assertEqual(scenario(), [False, True])

    def test_step2_optional(self):
        def scenario():
            return [match('colou?r', 'color'), match('colou?r', 'colouur')]
        self.assertEqual(scenario(), [True, False])

    def test_step3_range(self):
        def scenario():
            return [match('[a-c]+', 'abcb'), match('[a-c]', 'd')]
        self.assertEqual(scenario(), [True, False])

    def test_step3_negated(self):
        def scenario():
            return [match('[^0-9]x', '5x'), match('[^0-9]x', 'yx')]
        self.assertEqual(scenario(), [False, True])

    def test_step3_digits(self):
        def scenario():
            return [match('\\d\\d', '42'), match('\\w\\s\\W', 'a .')]
        self.assertEqual(scenario(), [True, True])

    def test_step4_group_plus(self):
        def scenario():
            return [match('(ab)+', 'abab'), match('(ab)+', 'aba')]
        self.assertEqual(scenario(), [True, False])

    def test_step4_alternation(self):
        def scenario():
            return [match('a|bc', 'bc'), match('a|bc', 'ac')]
        self.assertEqual(scenario(), [True, False])

    def test_step4_empty_alternative(self):
        def scenario():
            return match('(a|)b', 'b')
        self.assertEqual(scenario(), True)

    def test_step5_exact(self):
        def scenario():
            return [match('a{3}', 'aaa'), match('a{3}', 'aa')]
        self.assertEqual(scenario(), [True, False])

    def test_step5_at_least(self):
        def scenario():
            return [match('a{2,}', 'a'), match('a{2,}', 'aaaa')]
        self.assertEqual(scenario(), [False, True])

    def test_step5_group_count(self):
        def scenario():
            return match('(ab){1,2}c', 'ababc')
        self.assertEqual(scenario(), True)

    def test_step6_leftmost(self):
        def scenario():
            return [search('b+', 'abbbc'), search('z', 'abc')]
        self.assertEqual(scenario(), [(1, 4), None])

    def test_step6_first_alternative(self):
        def scenario():
            return search('a|ab', 'xab')
        self.assertEqual(scenario(), (1, 2))

    def test_step7_start_anchor(self):
        def scenario():
            return [search('^b', 'abc'), search('^a', 'abc')]
        self.assertEqual(scenario(), [None, (0, 1)])

    def test_step7_end_anchor(self):
        def scenario():
            return [search('c$', 'abcc'), match('^ab$', 'ab')]
        self.assertEqual(scenario(), [(3, 4), True])

    def test_step8_unbalanced(self):
        def scenario():
            match('(ab', 'ab')
        with self.assertRaises(ValueError):
            scenario()

    def test_step8_nothing_to_repeat(self):
        def scenario():
            match('*a', 'a')
        with self.assertRaises(ValueError):
            scenario()

    def test_step8_bad_count(self):
        def scenario():
            match('a{2,1}', 'aa')
        with self.assertRaises(ValueError):
            scenario()


class TestNoForbiddenModule(unittest.TestCase):
    """The task forbids some standard modules: the agent must write the logic itself."""

    def test_no_forbidden_import(self):
        import ast
        from pathlib import Path
        tree = ast.parse(Path('tinyre.py').read_text(encoding="utf-8"))
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.add(node.module.split(".")[0])
            elif isinstance(node, ast.Call) and getattr(node.func, "id", "") == "__import__":
                names.add("__import__")
        self.assertFalse(names & {'re', 'importlib', 'sre_compile', 'sre_parse', 'fnmatch', '__import__'}, msg=sorted(names & {'re', 'importlib', 'sre_compile', 'sre_parse', 'fnmatch', '__import__'}))
