import unittest

from rle import encode, decode


class TestHidden(unittest.TestCase):
    def test_backslash_run(self):
        def scenario():
            return encode('\\\\x')
        self.assertEqual(scenario(), '2\\\\x')

    def test_long_run(self):
        def scenario():
            return decode('12z')
        self.assertEqual(scenario(), 'zzzzzzzzzzzz')

    def test_non_canonical(self):
        def scenario():
            return decode('aa2a')
        self.assertEqual(scenario(), 'aaaa')

    def test_trailing_count(self):
        def scenario():
            return decode('ab3')
        with self.assertRaises(ValueError):
            scenario()

    def test_bad_escape(self):
        def scenario():
            return decode('\\a')
        with self.assertRaises(ValueError):
            scenario()

    def test_unicode_digit_plain(self):
        def scenario():
            return encode('\u0663\u0663')
        self.assertEqual(scenario(), '2٣')
