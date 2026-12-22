"""Invoice totals: VAT per line, an optional coupon, then shipping on small orders."""

REDUCED_RATE_CATEGORIES = {"food", "book"}
REDUCED_VAT = 0.055
STANDARD_VAT = 0.2
TEN_PERCENT_THRESHOLD = 50
FIVE_EUROS_OFF = 5
FREE_SHIPPING_FROM = 20
SHIPPING_FEE = 4.9


def vat_rate(item):
    """Return the VAT rate that applies to an item, from its optional category."""
    return REDUCED_VAT if item.get("cat") in REDUCED_RATE_CATEGORIES else STANDARD_VAT


def line_total(item):
    """Return the price of one line with VAT, after checking the item is valid."""
    if "price" not in item or "qty" not in item:
        raise ValueError("bad item")
    if item["qty"] <= 0:
        raise ValueError("bad qty")
    net = item["price"] * item["qty"]
    return net + net * vat_rate(item)


def apply_coupon(total, coupon):
    """Return the total after the coupon. TEN removes 10% from 50, FIVE removes 5 (never below 0)."""
    if coupon == "TEN":
        return total - total * 0.1 if total >= TEN_PERCENT_THRESHOLD else total
    if coupon == "FIVE":
        return max(total - FIVE_EUROS_OFF, 0)
    raise ValueError("bad coupon")


def add_shipping(total):
    """Add the shipping fee to non-empty orders below the free shipping threshold."""
    return total + SHIPPING_FEE if 0 < total < FREE_SHIPPING_FROM else total


def process(data):
    """Return the invoice lines (name and total with VAT) and the amount to pay."""
    if data is None:
        raise ValueError("no data")
    if "items" not in data:
        raise ValueError("no items")
    lines, total = [], 0
    for item in data["items"]:
        amount = line_total(item)
        lines.append({"name": item.get("name", "?"), "total": round(amount, 2)})
        total += amount
    if "coupon" in data:
        total = apply_coupon(total, data["coupon"])
    total = add_shipping(total)
    return {"lines": lines, "total": round(total, 2)}
