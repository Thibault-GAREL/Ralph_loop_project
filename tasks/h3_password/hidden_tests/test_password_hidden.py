import unittest

from password import check


class TestHidden(unittest.TestCase):
    def test_too_long(self):
        def scenario():
            return check('Ab1-' * 17)
        self.assertEqual(scenario(), ('weak', ['too long']))

    def test_three_kinds_no_other(self):
        def scenario():
            return check('Abcdefghijk1')
        self.assertEqual(scenario(), ('ok', []))

    def test_two_kinds(self):
        def scenario():
            return check('abcdefghijkl1')
        self.assertEqual(scenario(), ('weak', ['needs 3 kinds of characters']))

    def test_not_a_string(self):
        def scenario():
            return check(12345678901234)
        with self.assertRaises(TypeError):
            scenario()
