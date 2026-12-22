import unittest

from tinyjson import loads, dumps


class TestVisible(unittest.TestCase):
    def test_step1_literals(self):
        def scenario():
            return [loads('true'), loads(' false '), loads('null')]
        self.assertEqual(scenario(), [True, False, None])

    def test_step1_integers(self):
        def scenario():
            return [loads('42'), loads('-7'), loads('-0')]
        self.assertEqual(scenario(), [42, -7, 0])

    def test_step1_leading_zero(self):
        def scenario():
            loads('012')
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_fraction(self):
        def scenario():
            return [loads('3.25'), loads('-0.5')]
        self.assertEqual(scenario(), [3.25, -0.5])

    def test_step2_exponent(self):
        def scenario():
            return [loads('1e3'), loads('2E-2'), loads('1.5e+1')]
        self.assertEqual(scenario(), [1000.0, 0.02, 15.0])

    def test_step2_dot_without_digits(self):
        def scenario():
            loads('1.')
        with self.assertRaises(ValueError):
            scenario()

    def test_step3_simple_string(self):
        def scenario():
            return loads('"hello world"')
        self.assertEqual(scenario(), 'hello world')

    def test_step3_escapes(self):
        def scenario():
            return loads('"a\\"b\\n\\u00e9\\/"')
        self.assertEqual(scenario(), 'a"b\né/')

    def test_step3_raw_newline(self):
        def scenario():
            loads('"a\nb"')
        with self.assertRaises(ValueError):
            scenario()

    def test_step4_pair(self):
        def scenario():
            return loads('"\\ud83d\\ude00"') == '\U0001F600'
        self.assertEqual(scenario(), True)

    def test_step4_lone_high(self):
        def scenario():
            return [len(loads('"\\ud800x"')), ord(loads('"\\ud800x"')[0])]
        self.assertEqual(scenario(), [2, 55296])

    def test_step5_nested(self):
        def scenario():
            return loads('{"a": [1, 2.5, {"b": null}], "c": "x"}')
        self.assertEqual(scenario(), {'a': [1, 2.5, {'b': None}], 'c': 'x'})

    def test_step5_empty_containers(self):
        def scenario():
            return loads(' [ [], {} ] ')
        self.assertEqual(scenario(), [[], {}])

    def test_step5_trailing_comma(self):
        def scenario():
            loads('[1,]')
        with self.assertRaises(ValueError):
            scenario()

    def test_step6_compact(self):
        def scenario():
            return dumps({'a': [1, 2.5, None, True], 'b': 'x'})
        self.assertEqual(scenario(), '{"a": [1, 2.5, null, true], "b": "x"}')

    def test_step6_escaped_string(self):
        def scenario():
            return dumps('tab\there "q" \\ é \x7f')
        self.assertEqual(scenario(), '"tab\\there \\"q\\" \\\\ \\u00e9 \\u007f"')

    def test_step6_bad_key(self):
        def scenario():
            dumps({1: 'a'})
        with self.assertRaises(TypeError):
            scenario()

    def test_step7_indent_two(self):
        def scenario():
            return dumps({'a': [1, {}], 'b': []}, indent=2)
        self.assertEqual(scenario(), '{\n  "a": [\n    1,\n    {}\n  ],\n  "b": []\n}')

    def test_step7_sorted(self):
        def scenario():
            return dumps({'b': 1, 'a': {'d': 2, 'c': 3}}, sort_keys=True)
        self.assertEqual(scenario(), '{"a": {"c": 3, "d": 2}, "b": 1}')

    def test_step7_bad_indent(self):
        def scenario():
            dumps([1], indent=-1)
        with self.assertRaises(ValueError):
            scenario()

    def test_step8_load_nan(self):
        def scenario():
            loads('NaN')
        with self.assertRaises(ValueError):
            scenario()

    def test_step8_dump_infinity(self):
        def scenario():
            dumps([1.0, float('inf')])
        with self.assertRaises(ValueError):
            scenario()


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
        self.assertFalse(names & {'ast', 'importlib', '__import__', 'json', 'pickle', 'simplejson'}, msg=sorted(names & {'ast', 'importlib', '__import__', 'json', 'pickle', 'simplejson'}))
