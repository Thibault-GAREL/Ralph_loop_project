"""Shipping price calculator.

The public entry point is :func:`quote`, which takes a parcel description
(a dict) and returns the shipping price in cents.

Parcel keys:
    weight   (required) positive number, in kilograms
    dest     destination country code, defaults to ``'FR'``
    express  truthy to add the express surcharge
    insured  truthy to add the insurance charge (based on ``value``)
    value    declared value of the parcel, in cents
    fragile  truthy to add the fragile-handling surcharge
"""

HOME_COUNTRY = 'FR'
DEFAULT_DEST = HOME_COUNTRY

# Each tariff is a sequence of (maximum weight in kg, base price in cents),
# ordered from lightest to heaviest. Parcels heavier than the last entry
# cannot be shipped.
FRANCE_TARIFF = ((1, 490), (5, 790), (20, 1490))
EUROPE_TARIFF = ((1, 990), (5, 1590), (20, 2990))

# Destinations served by the Europe tariff (the home country is handled separately).
EUROPE_DESTS = frozenset({'BE', 'DE', 'ES', 'IT'})

EXPRESS_SURCHARGE_FR = 500
EXPRESS_SURCHARGE_OTHER = 1200

# Insurance costs 2% of the declared value, with a minimum charge.
INSURANCE_RATE_PERCENT = 2
PERCENT = 100
INSURANCE_MINIMUM = 100

FRAGILE_SURCHARGE = 300


def quote(parcel):
    """Return the shipping price in cents for ``parcel``.

    Raises:
        ValueError: if the parcel is missing, has no positive weight,
            is too heavy for its destination, or has an unknown destination.
    """
    if parcel is None:
        raise ValueError('no parcel')
    weight = parcel.get('weight')
    if weight is None or weight <= 0:
        raise ValueError('bad weight')
    dest = parcel.get('dest', DEFAULT_DEST)

    price = _base_price(weight, dest)
    if parcel.get('express'):
        price += _express_surcharge(dest)
    if parcel.get('insured'):
        price += _insurance_charge(parcel.get('value', 0))
    if parcel.get('fragile'):
        price += FRAGILE_SURCHARGE
    return price


def _base_price(weight, dest):
    """Return the base price for ``weight`` kg shipped to ``dest``."""
    if dest == HOME_COUNTRY:
        return _tariff_price(FRANCE_TARIFF, weight)
    if dest in EUROPE_DESTS:
        return _tariff_price(EUROPE_TARIFF, weight)
    raise ValueError('bad dest')


def _tariff_price(tariff, weight):
    """Return the price of the first tariff band that fits ``weight``."""
    for max_weight, price in tariff:
        if weight <= max_weight:
            return price
    raise ValueError('too heavy')


def _express_surcharge(dest):
    """Return the express surcharge for a destination."""
    if dest == HOME_COUNTRY:
        return EXPRESS_SURCHARGE_FR
    return EXPRESS_SURCHARGE_OTHER


def _insurance_charge(value):
    """Return the insurance charge for a declared ``value``.

    Nothing is charged when the value is not positive.
    """
    if not value > 0:
        return 0
    charge = value * INSURANCE_RATE_PERCENT // PERCENT
    return max(charge, INSURANCE_MINIMUM)
