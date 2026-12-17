import unittest

from checkout import checkout


class TestVisible(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        def scenario():
            return checkout([('pen', 250, 4)])
        self.assertEqual(scenario(), {'subtotal': 1000, 'discount': 0, 'shipping': 499, 'total': 1499})

    def test_bulk_discount(self):
        def scenario():
            return checkout([('cup', 1265, 10)])
        self.assertEqual(scenario(), {'subtotal': 12650, 'discount': 1265, 'shipping': 0, 'total': 11385})

    def test_save5(self):
        def scenario():
            return checkout([('book', 2399, 3)], coupon='SAVE5')
        self.assertEqual(scenario(), {'subtotal': 7197, 'discount': 360, 'shipping': 0, 'total': 6837})

    def test_shipping_threshold(self):
        def scenario():
            return checkout([('mug', 1500, 2)])
        self.assertEqual(scenario(), {'subtotal': 3000, 'discount': 0, 'shipping': 499, 'total': 3499})
