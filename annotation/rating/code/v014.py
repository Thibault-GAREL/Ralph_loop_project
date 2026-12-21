"""Restock planning: decide what to reorder for each SKU and how urgently.

The main entry point is :func:`plan`. For every SKU it estimates the average
daily sales over a recent window, works out how much stock is needed to cover
the supplier lead time plus a safety buffer, and proposes an order rounded up
to whole packs. SKUs whose stock will not cover the lead time are flagged
``'urgent'``; the rest are ``'normal'``.
"""
import math

DEFAULT_LEAD_TIME_DAYS = 7
SALES_WINDOW_DAYS = 28
SAFETY_DAYS = 3
MIN_ORDER_QTY = 5
ORDER_PACK_SIZE = 5

URGENT = 'urgent'
NORMAL = 'normal'


def average_daily_sales(daily_sales):
    """Return the mean of the most recent sales days, or 0 if there are none.

    Only the last ``SALES_WINDOW_DAYS`` entries are used.
    """
    if len(daily_sales) == 0:
        return 0
    recent = daily_sales[-SALES_WINDOW_DAYS:]
    return sum(recent) / len(recent)


def round_up_to_multiple(value, multiple):
    """Round a non-negative number up to the next whole multiple."""
    remainder = value % multiple
    if remainder == 0:
        return value
    return value + (multiple - remainder)


def order_quantity(shortfall):
    """Turn a positive shortfall into a whole order of at least the minimum, in full packs."""
    whole_units = math.ceil(shortfall)
    at_least_minimum = max(whole_units, MIN_ORDER_QTY)
    return round_up_to_multiple(at_least_minimum, ORDER_PACK_SIZE)


def priority_for(avg_sales, lead_time, on_hand):
    """Return ``URGENT`` if stock runs out before the lead time ends, else ``NORMAL``."""
    if avg_sales * lead_time > on_hand:
        return URGENT
    return NORMAL


def plan_for_sku(sku, on_hand, daily_sales, lead_time):
    """Return an order line for one SKU, or ``None`` if no order is needed."""
    avg_sales = average_daily_sales(daily_sales)
    demand_during_lead = avg_sales * lead_time
    target_stock = demand_during_lead + avg_sales * SAFETY_DAYS
    if on_hand >= target_stock:
        return None
    shortfall = target_stock - on_hand
    return {
        'sku': sku,
        'order': order_quantity(shortfall),
        'priority': priority_for(avg_sales, lead_time, on_hand),
    }


def plan(stock, sales, lead=DEFAULT_LEAD_TIME_DAYS):
    """Build a restock plan from current stock and recent sales.

    Args:
        stock: mapping of SKU to units on hand (must be non-negative).
        sales: mapping of SKU to a sequence of daily sales quantities.
        lead: supplier lead time in days (must be at least 1).

    Returns:
        A list of ``{'sku', 'order', 'priority'}`` dicts, with urgent lines
        first. Within each group, lines follow sorted SKU order.

    Raises:
        ValueError: if ``lead`` is below 1 or any stock level is negative.
    """
    if lead < 1:
        raise ValueError('bad lead time')
    urgent_lines = []
    normal_lines = []
    for sku in sorted(stock):
        on_hand = stock[sku]
        if on_hand < 0:
            raise ValueError('negative stock')
        line = plan_for_sku(sku, on_hand, sales.get(sku, []), lead)
        if line is None:
            continue
        if line['priority'] == URGENT:
            urgent_lines.append(line)
        else:
            normal_lines.append(line)
    return urgent_lines + normal_lines
