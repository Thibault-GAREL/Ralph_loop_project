"""Shipping price calculator.

Prices are in cents. A parcel is a dict with these keys:

* ``weight`` (required): weight in kg, must be greater than 0.
* ``dest``: destination country code, defaults to ``DOMESTIC_COUNTRY``.
* ``express``: truthy to add an express surcharge.
* ``insured``: truthy to add an insurance fee based on ``value``.
* ``value``: declared value in cents, used only when insured.
* ``fragile``: truthy to add a fragile-handling surcharge.
"""

DOMESTIC_COUNTRY = 'FR'
DEFAULT_DESTINATION = DOMESTIC_COUNTRY
EUROPEAN_COUNTRIES = ('BE', 'DE', 'ES', 'IT')

# Weight bands as (maximum weight in kg, base price in cents), checked in order.
DOMESTIC_BANDS = ((1, 490), (5, 790), (20, 1490))
EUROPEAN_BANDS = ((1, 990), (5, 1590), (20, 2990))

EXPRESS_SURCHARGE_DOMESTIC = 500
EXPRESS_SURCHARGE_INTERNATIONAL = 1200

# Insurance is INSURANCE_RATE_PERCENT percent of the declared value,
# but never less than INSURANCE_MINIMUM.
INSURANCE_RATE_PERCENT = 2
PERCENT = 100
INSURANCE_MINIMUM = 100

FRAGILE_SURCHARGE = 300


def _bands_for(destination):
    """Return the weight-band table for a destination country.

    Raises ValueError('bad dest') if the destination is not served.
    """
    if destination == DOMESTIC_COUNTRY:
        return DOMESTIC_BANDS
    if destination in EUROPEAN_COUNTRIES:
        return EUROPEAN_BANDS
    raise ValueError('bad dest')


def _base_price(weight, bands):
    """Return the base price for a weight from a band table.

    Raises ValueError('too heavy') if the weight exceeds every band.
    """
    for max_weight, price in bands:
        if weight <= max_weight:
            return price
    raise ValueError('too heavy')


def _express_surcharge(destination):
    """Return the express surcharge for a destination."""
    if destination == DOMESTIC_COUNTRY:
        return EXPRESS_SURCHARGE_DOMESTIC
    return EXPRESS_SURCHARGE_INTERNATIONAL


def _insurance_fee(value):
    """Return the insurance fee for a positive declared value."""
    fee = value * INSURANCE_RATE_PERCENT // PERCENT
    return max(fee, INSURANCE_MINIMUM)


def quote(parcel):
    """Return the shipping price of a parcel in cents.

    Raises ValueError with one of 'no parcel', 'bad weight', 'bad dest'
    or 'too heavy' when the parcel cannot be shipped.
    """
    if parcel is None:
        raise ValueError('no parcel')

    weight = parcel.get('weight')
    if weight is None or weight <= 0:
        raise ValueError('bad weight')

    destination = parcel.get('dest', DEFAULT_DESTINATION)
    price = _base_price(weight, _bands_for(destination))

    if parcel.get('express'):
        price += _express_surcharge(destination)

    if parcel.get('insured'):
        value = parcel.get('value', 0)
        if value > 0:
            price += _insurance_fee(value)

    if parcel.get('fragile'):
        price += FRAGILE_SURCHARGE

    return price
