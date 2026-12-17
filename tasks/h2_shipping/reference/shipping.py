"""Shipping quotes in cents: a price per weight bracket and zone, plus options."""

WEIGHT_BRACKETS = [1, 5, 20]
PRICES = {"domestic": [490, 790, 1490], "europe": [990, 1590, 2990]}
ZONES = {"FR": "domestic", "BE": "europe", "DE": "europe", "ES": "europe", "IT": "europe"}
EXPRESS_FEE = {"domestic": 500, "europe": 1200}
INSURANCE_PERCENT = 2
MIN_INSURANCE = 100
FRAGILE_FEE = 300


def base_price(weight, zone):
    """Return the price of the first weight bracket that fits, or raise if the parcel is too heavy."""
    for limit, price in zip(WEIGHT_BRACKETS, PRICES[zone]):
        if weight <= limit:
            return price
    raise ValueError("too heavy")


def insurance(value):
    """Return the insurance fee: a percentage of the declared value, with a minimum, 0 without value."""
    if value <= 0:
        return 0
    return max(value * INSURANCE_PERCENT // 100, MIN_INSURANCE)


def zone_of(destination):
    """Return the shipping zone of a destination country, or raise for an unknown one."""
    if destination not in ZONES:
        raise ValueError("bad dest")
    return ZONES[destination]


def quote(parcel):
    """Return the price in cents for a parcel and its options."""
    if parcel is None:
        raise ValueError("no parcel")
    weight = parcel.get("weight")
    if weight is None or weight <= 0:
        raise ValueError("bad weight")
    zone = zone_of(parcel.get("dest", "FR"))
    price = base_price(weight, zone)
    if parcel.get("express"):
        price += EXPRESS_FEE[zone]
    if parcel.get("insured"):
        price += insurance(parcel.get("value", 0))
    if parcel.get("fragile"):
        price += FRAGILE_FEE
    return price
