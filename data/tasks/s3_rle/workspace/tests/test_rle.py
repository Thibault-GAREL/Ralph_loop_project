import unittest

from rle import encode, decode


class TestVisible(unittest.TestCase):
    def test_simple_runs(self):
        def scenario():
            return encode('aaabcc')
        self.assertEqual(scenario(), '3ab2c')

    def test_digits_escaped(self):
        def scenario():
            return encode('5551')
        self.assertEqual(scenario(), '3\\5\\1')

    def test_decode_back(self):
        def scenario():
            return decode('3ab2c')
        self.assertEqual(scenario(), 'aaabcc')

    def test_count_one_rejected(self):
        def scenario():
            return decode('1a')
        with self.assertRaises(ValueError):
            scenario()
