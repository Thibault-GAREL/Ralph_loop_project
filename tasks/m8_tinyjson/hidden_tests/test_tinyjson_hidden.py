import unittest

from tinyjson import loads, dumps


class TestHidden(unittest.TestCase):
    def test_step1_trailing_garbage(self):
        def scenario():
            loads('1 2')
        with self.assertRaises(ValueError):
            scenario()

    def test_step1_empty_text(self):
        def scenario():
            loads('  ')
        with self.assertRaises(ValueError):
            scenario()

    def test_step1_not_a_str(self):
        def scenario():
            loads(b'1')
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_dot_first(self):
        def scenario():
            loads('.5')
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_exponent_without_digits(self):
        def scenario():
            loads('1e')
        with self.assertRaises(ValueError):
            scenario()

    def test_step3_unknown_escape(self):
        def scenario():
            loads('"\\x41"')
        with self.assertRaises(ValueError):
            scenario()

    def test_step3_unterminated(self):
        def scenario():
            loads('"abc')
        with self.assertRaises(ValueError):
            scenario()

    def test_step3_short_unicode(self):
        def scenario():
            loads('"\\u12"')
        with self.assertRaises(ValueError):
            scenario()

    def test_step4_low_then_high(self):
        def scenario():
            return [ord(c) for c in loads('"\\udc00\\ud800"')]
        self.assertEqual(scenario(), [56320, 55296])

    def test_step4_upper_case_pair(self):
        def scenario():
            return loads('"\\uD834\\uDD1E"') == '\U0001D11E'
        self.assertEqual(scenario(), True)

    def test_step5_duplicate_key(self):
        def scenario():
            return list(loads('{"a": 1, "b": 2, "a": 3}').items())
        self.assertEqual(scenario(), [('a', 3), ('b', 2)])

    def test_step5_key_not_string(self):
        def scenario():
            loads('{1: 2}')
        with self.assertRaises(ValueError):
            scenario()

    def test_step5_unclosed(self):
        def scenario():
            loads('[1, [2]')
        with self.assertRaises(ValueError):
            scenario()

    def test_step6_astral(self):
        def scenario():
            return dumps('\U0001F600')
        self.assertEqual(scenario(), '"\\ud83d\\ude00"')

    def test_step6_tuple_and_empty(self):
        def scenario():
            return dumps((1, [], {}, ''))
        self.assertEqual(scenario(), '[1, [], {}, ""]')

    def test_step6_set_type(self):
        def scenario():
            dumps({1, 2})
        with self.assertRaises(TypeError):
            scenario()

    def test_step7_indent_zero(self):
        def scenario():
            return dumps([1, [2]], indent=0)
        self.assertEqual(scenario(), '[\n1,\n[\n2\n]\n]')

    def test_step7_bool_indent(self):
        def scenario():
            dumps([1], indent=True)
        with self.assertRaises(ValueError):
            scenario()

    def test_step8_load_minus_infinity(self):
        def scenario():
            loads('[-Infinity]')
        with self.assertRaises(ValueError):
            scenario()

    def test_step8_dump_nan_in_dict(self):
        def scenario():
            dumps({'a': {'b': float('nan')}})
        with self.assertRaises(ValueError):
            scenario()
