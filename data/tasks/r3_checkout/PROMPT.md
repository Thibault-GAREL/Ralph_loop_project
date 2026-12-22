Write `checkout.py` with `checkout(items, coupon=None)` returning a dict with the keys `"subtotal"`, `"discount"`, `"shipping"` and `"total"`, all integer cents.

- `items` is a list of tuples `(sku, unit_price, qty)`: `sku` a non-empty `str`, `unit_price` an `int >= 0` in cents, `qty` an `int >= 1`. Anything else raises `ValueError`.
- `subtotal` is the sum of `unit_price * qty` over the lines.
- Bulk discount: a line with `qty >= 10` gets 10% off its amount, rounded half up to the cent.
- Coupon, applied to `subtotal` minus the bulk discounts (call it `net`): `None` (no coupon), `"SAVE5"` = 5% of `net` rounded half up, `"FLAT10"` = 1000 cents when `net >= 5000`, otherwise 0. Any other coupon raises `ValueError`.
- `discount` is the bulk discounts plus the coupon discount.
- Shipping: 499 cents when `0 < subtotal - discount < 3000`, otherwise 0.
- `total = subtotal - discount + shipping`.

The tests in `tests/` check your work. Run them with `python3 -m unittest`. Do not modify the tests.
