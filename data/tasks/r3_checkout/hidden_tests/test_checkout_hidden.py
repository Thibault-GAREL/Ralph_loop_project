import unittest

from checkout import checkout


class TestHidden(unittest.TestCase):
    def test_exactly_3000_other_cart(self):
        def scenario():
            return checkout([('a', 1000, 3)])
        self.assertEqual(scenario(), {'subtotal': 3000, 'discount': 0, 'shipping': 0, 'total': 3000})

    def test_flat10_below_threshold(self):
        def scenario():
            return checkout([('a', 4999, 1)], coupon='FLAT10')
        self.assertEqual(scenario(), {'subtotal': 4999, 'discount': 0, 'shipping': 0, 'total': 4999})

    def test_flat10_after_bulk(self):
        def scenario():
            return checkout([('a', 550, 10)], coupon='FLAT10')
        self.assertEqual(scenario(), {'subtotal': 5500, 'discount': 550, 'shipping': 0, 'total': 4950})

    def test_unknown_coupon(self):
        def scenario():
            return checkout([('a', 100, 1)], coupon='save5')
        with self.assertRaises(ValueError):
            scenario()

    def test_zero_quantity(self):
        def scenario():
            return checkout([('a', 100, 0)])
        with self.assertRaises(ValueError):
            scenario()

    def test_empty_cart(self):
        def scenario():
            return checkout([])
        self.assertEqual(scenario(), {'subtotal': 0, 'discount': 0, 'shipping': 0, 'total': 0})
