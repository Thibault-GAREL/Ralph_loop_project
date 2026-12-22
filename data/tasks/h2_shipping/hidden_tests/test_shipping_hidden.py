import unittest

from shipping import quote


class TestHidden(unittest.TestCase):
    def test_bad_destination_order(self):
        def scenario():
            return quote({'weight': 25, 'dest': 'US'})
        with self.assertRaises(ValueError):
            scenario()

    def test_insured_without_value(self):
        def scenario():
            return quote({'weight': 3, 'insured': True})
        self.assertEqual(scenario(), 790)

    def test_everything(self):
        def scenario():
            return quote({'weight': 20, 'dest': 'IT', 'express': 1, 'insured': 1, 'value': 99999, 'fragile': 1})
        self.assertEqual(scenario(), 6489)

    def test_zero_weight(self):
        def scenario():
            return quote({'weight': 0})
        with self.assertRaises(ValueError):
            scenario()
