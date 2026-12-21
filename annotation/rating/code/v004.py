"""Shipping price calculator.

The public entry point is :func:`quote`, which takes a parcel description
(a dict) and returns the price in cents.
"""

# Destination codes.
HOME_COUNTRY = 'FR'
EUROPE_DESTINATIONS = frozenset({'BE', 'DE', 'ES', 'IT'})
DEFAULT_DESTINATION = HOME_COUNTRY

# Weight bands as (maximum weight in kg, price in cents), checked in order.
# Anything heavier than the last band is rejected.
HOME_WEIGHT_BANDS = ((1, 490), (5, 790), (20, 1490))
EUROPE_WEIGHT_BANDS = ((1, 990), (5, 1590), (20, 2990))

# Surcharges, in cents.
EXPRESS_SURCHARGE_HOME = 500
EXPRESS_SURCHARGE_EUROPE = 1200
FRAGILE_SURCHARGE = 300

# Insurance: 2% of the declared value, with a minimum fee.
INSURANCE_RATE_PERCENT = 2
INSURANCE_MINIMUM_FEE = 100


def quote(parcel):
    """Return the shipping price of ``parcel`` in cents.

    ``parcel`` is a dict with keys:
        weight   -- required, must be > 0 (kg)
        dest     -- destination code, defaults to 'FR'
        express  -- truthy for express delivery
        insured  -- truthy to add insurance
        value    -- declared value used for insurance, defaults to 0
        fragile  -- truthy for the fragile surcharge

    Raises ValueError for a missing parcel, a bad weight, an unknown
    destination, or a weight above the maximum band.
    """
    if parcel is None:
        raise ValueError('no parcel')
    weight = parcel.get('weight')
    if weight is None or weight <= 0:
        raise ValueError('bad weight')
    destination = parcel.get('dest', DEFAULT_DESTINATION)

    price = _base_price(weight, destination)
    if parcel.get('express'):
        price += _express_surcharge(destination)
    if parcel.get('insured'):
        price += _insurance_fee(parcel.get('value', 0))
    if parcel.get('fragile'):
        price += FRAGILE_SURCHARGE
    return price


def _base_price(weight, destination):
    """Return the weight-band price for a destination, or raise ValueError."""
    if destination == HOME_COUNTRY:
        bands = HOME_WEIGHT_BANDS
    elif destination in EUROPE_DESTINATIONS:
        bands = EUROPE_WEIGHT_BANDS
    else:
        raise ValueError('bad dest')
    return _band_price(weight, bands)


def _band_price(weight, bands):
    """Return the price of the first band whose limit covers ``weight``."""
    for max_weight, price in bands:
        if weight <= max_weight:
            return price
    raise ValueError('too heavy')


def _express_surcharge(destination):
    """Return the express surcharge for a destination."""
    if destination == HOME_COUNTRY:
        return EXPRESS_SURCHARGE_HOME
    return EXPRESS_SURCHARGE_EUROPE


def _insurance_fee(value):
    """Return the insurance fee for a declared value (0 if value is not positive)."""
    if not value > 0:
        return 0
    fee = value * INSURANCE_RATE_PERCENT // 100
    return max(fee, INSURANCE_MINIMUM_FEE)
