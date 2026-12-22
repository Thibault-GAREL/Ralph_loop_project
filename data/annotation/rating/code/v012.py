"""Restocking planner: works out how much of each SKU to reorder.

The rule of thumb is simple. Keep enough stock on hand to cover the lead
time plus a safety buffer, both measured in days of average sales. When
stock falls short, order the gap, rounded up to a whole pack size. A SKU
is "urgent" when stock will run out before a reorder could arrive.
"""

import math

MIN_LEAD_DAYS = 1          # shortest lead time we accept
DEFAULT_LEAD_DAYS = 7      # days between placing an order and receiving it
HISTORY_WINDOW_DAYS = 28   # only the most recent sales days are averaged
SAFETY_STOCK_DAYS = 3      # buffer, in days of average sales, kept on hand
MIN_ORDER_QTY = 5          # smallest order we will place
ORDER_MULTIPLE = 5         # orders are rounded up to a multiple of this

URGENT = 'urgent'
NORMAL = 'normal'


def _validate_lead(lead):
    """Raise ValueError if the lead time is less than one day."""
    if lead < MIN_LEAD_DAYS:
        raise ValueError('bad lead time')


def _average_daily_sales(history):
    """Return the mean of the most recent sales days, or 0 if there are none."""
    if len(history) == 0:
        return 0
    recent = history[-HISTORY_WINDOW_DAYS:]
    return sum(recent) / len(recent)


def _round_up(value):
    """Round a number up to the next whole number."""
    return math.ceil(value)


def _order_quantity(shortfall):
    """Turn a shortfall into an order: at least MIN_ORDER_QTY, a multiple of ORDER_MULTIPLE."""
    quantity = max(_round_up(shortfall), MIN_ORDER_QTY)
    remainder = quantity % ORDER_MULTIPLE
    if remainder != 0:
        quantity += ORDER_MULTIPLE - remainder
    return quantity


def _build_line(sku, on_hand, avg, lead):
    """Return the reorder line for one SKU that is below its target stock."""
    lead_demand = avg * lead
    target = lead_demand + avg * SAFETY_STOCK_DAYS
    return {
        'sku': sku,
        'order': _order_quantity(target - on_hand),
        'priority': URGENT if lead_demand > on_hand else NORMAL,
    }


def plan(stock, sales, lead=DEFAULT_LEAD_DAYS):
    """Return the reorder lines for every SKU that is below its target stock.

    stock: dict of SKU -> units on hand (must not be negative).
    sales: dict of SKU -> list of daily unit sales, oldest first.
    lead:  lead time in days (must be at least 1).

    Each line is {'sku', 'order', 'priority'}. Urgent lines come first;
    otherwise lines follow SKU order.
    """
    _validate_lead(lead)
    lines = []
    for sku in sorted(stock):
        on_hand = stock[sku]
        if on_hand < 0:
            raise ValueError('negative stock')
        avg = _average_daily_sales(sales.get(sku, []))
        target = avg * lead + avg * SAFETY_STOCK_DAYS
        if on_hand < target:
            lines.append(_build_line(sku, on_hand, avg, lead))
    # sorted() is stable, so SKU order is kept within each priority group.
    return sorted(lines, key=lambda line: line['priority'] != URGENT)
