import unittest

from invoice import process


class TestInvoice(unittest.TestCase):
    def test_standard_rate(self):
        out = process({"items": [{"name": "pen", "price": 10, "qty": 3}]})
        self.assertEqual(out["lines"], [{"name": "pen", "total": 36.0}])
        self.assertEqual(out["total"], 36.0)

    def test_reduced_rate_and_shipping(self):
        out = process({"items": [{"name": "bread", "price": 2, "qty": 2, "cat": "food"}]})
        self.assertEqual(out["total"], 9.12)

    def test_coupon_ten(self):
        out = process({"items": [{"price": 50, "qty": 1}], "coupon": "TEN"})
        self.assertEqual(out["total"], 54.0)

    def test_errors(self):
        with self.assertRaisesRegex(ValueError, "no data"):
            process(None)
        with self.assertRaisesRegex(ValueError, "bad qty"):
            process({"items": [{"price": 1, "qty": 0}]})
