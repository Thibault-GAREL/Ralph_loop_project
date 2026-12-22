import unittest

from shipping import quote


class TestVisible(unittest.TestCase):
    def test_domestic(self):
        def scenario():
            return quote({'weight': 2})
        self.assertEqual(scenario(), 790)

    def test_europe_express(self):
        def scenario():
            return quote({'weight': 0.5, 'dest': 'DE', 'express': True})
        self.assertEqual(scenario(), 2190)

    def test_insured_minimum(self):
        def scenario():
            return quote({'weight': 1, 'insured': True, 'value': 1000})
        self.assertEqual(scenario(), 590)

    def test_too_heavy(self):
        def scenario():
            return quote({'weight': 21})
        with self.assertRaises(ValueError):
            scenario()
