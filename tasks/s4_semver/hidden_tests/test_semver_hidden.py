import unittest

from semver import parse, compare, sort_versions


class TestHidden(unittest.TestCase):
    def test_numeric_identifiers(self):
        def scenario():
            return compare('1.0.0-rc.10', '1.0.0-rc.2')
        self.assertEqual(scenario(), 1)

    def test_numeric_lower_than_alpha(self):
        def scenario():
            return compare('1.0.0-1', '1.0.0-alpha')
        self.assertEqual(scenario(), -1)

    def test_shorter_lower(self):
        def scenario():
            return compare('1.0.0-alpha', '1.0.0-alpha.1')
        self.assertEqual(scenario(), -1)

    def test_build_ignored(self):
        def scenario():
            return compare('1.0.0+a', '1.0.0+b')
        self.assertEqual(scenario(), 0)

    def test_v_prefix(self):
        def scenario():
            return parse('v1.0.0')
        with self.assertRaises(ValueError):
            scenario()

    def test_build_leading_zero_ok(self):
        def scenario():
            return parse('1.0.0+007')
        self.assertEqual(scenario(), (1, 0, 0, (), ('007',)))
