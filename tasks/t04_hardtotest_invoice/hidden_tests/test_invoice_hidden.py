import unittest

from invoice import process


class TestInvoiceHidden(unittest.TestCase):
    def test_coupon_five_floor(self):
        out = process({"items": [{"name": "gum", "price": 1, "qty": 1}], "coupon": "FIVE"})
        self.assertEqual(out["total"], 0)

    def test_book_rate_and_default_name(self):
        out = process({"items": [{"price": 30, "qty": 1, "cat": "book"}]})
        self.assertEqual(out["lines"], [{"name": "?", "total": 31.65}])

    def test_errors(self):
        for data, message in [({}, "no items"), ({"items": [{"price": 1}]}, "bad item"),
                              ({"items": [], "coupon": "X"}, "bad coupon")]:
            with self.assertRaisesRegex(ValueError, message):
                process(data)
