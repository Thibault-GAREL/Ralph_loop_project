import unittest

from semver import parse, compare, sort_versions


class TestVisible(unittest.TestCase):
    def test_parse_full(self):
        def scenario():
            return parse('1.2.3-alpha.1+exp.sha.5114f85')
        self.assertEqual(scenario(), (1, 2, 3, ('alpha', 1), ('exp', 'sha', '5114f85')))

    def test_prerelease_lower(self):
        def scenario():
            return compare('1.0.0-alpha', '1.0.0')
        self.assertEqual(scenario(), -1)

    def test_sort(self):
        def scenario():
            return sort_versions(['1.0.0', '1.0.0-beta', '0.9.12', '1.0.0-alpha.1'])
        self.assertEqual(scenario(), ['0.9.12', '1.0.0-alpha.1', '1.0.0-beta', '1.0.0'])

    def test_leading_zero(self):
        def scenario():
            return parse('01.2.3')
        with self.assertRaises(ValueError):
            scenario()
