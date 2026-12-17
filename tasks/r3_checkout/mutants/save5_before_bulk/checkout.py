SHIPPING = 499
FREE_SHIPPING_FROM = 3000


def _percent_half_up(amount, percent):
    return (amount * percent + 50) // 100


def _check(items):
    if not isinstance(items, list):
        raise ValueError("items must be a list")
    for item in items:
        if not isinstance(item, tuple) or len(item) != 3:
            raise ValueError("bad line")
        sku, price, qty = item
        if not isinstance(sku, str) or not sku:
            raise ValueError("bad sku")
        for value, low in ((price, 0), (qty, 1)):
            if not isinstance(value, int) or isinstance(value, bool) or value < low:
                raise ValueError("bad number")


def checkout(items, coupon=None):
    _check(items)
    subtotal = sum(price * qty for _, price, qty in items)
    bulk = sum(_percent_half_up(price * qty, 10) for _, price, qty in items if qty >= 10)
    net = subtotal - bulk
    if coupon is None:
        coupon_off = 0
    elif coupon == "SAVE5":
        coupon_off = _percent_half_up(subtotal, 5)
    elif coupon == "FLAT10":
        coupon_off = 1000 if net >= 5000 else 0
    else:
        raise ValueError(f"unknown coupon {coupon!r}")
    discount = bulk + coupon_off
    after = subtotal - discount
    shipping = SHIPPING if 0 < after < FREE_SHIPPING_FROM else 0
    return {"subtotal": subtotal, "discount": discount, "shipping": shipping, "total": after + shipping}
