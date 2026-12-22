"""Stock replenishment planning.

Given current stock levels and recent daily sales per SKU, work out how many
units of each SKU to reorder, and whether the reorder is urgent.
"""

import math

DEFAULT_LEAD_DAYS = 7
MIN_LEAD_DAYS = 1
SALES_WINDOW_DAYS = 28
SAFETY_STOCK_DAYS = 3
MIN_ORDER_QTY = 5
ORDER_QTY_STEP = 5

URGENT = 'urgent'
NORMAL = 'normal'


def average_daily_sales(sales):
    """Return the mean daily sales over the most recent sales window.

    Only the last SALES_WINDOW_DAYS entries are used. Returns 0 when there
    is no sales history.
    """
    if not sales:
        return 0
    window = sales[-SALES_WINDOW_DAYS:]
    return sum(window) / len(window)


def round_up_order(quantity):
    """Round a required quantity up to a whole number that is a valid order.

    The quantity is rounded up to the next whole unit, raised to
    MIN_ORDER_QTY if smaller, then rounded up to a multiple of ORDER_QTY_STEP.
    """
    units = math.ceil(quantity)
    units = max(units, MIN_ORDER_QTY)
    remainder = units % ORDER_QTY_STEP
    if remainder:
        units += ORDER_QTY_STEP - remainder
    return units


def build_order(sku, stock_level, avg_sales, lead_days):
    """Return an order line for one SKU, or None if no order is needed."""
    demand_during_lead = avg_sales * lead_days
    safety_stock = avg_sales * SAFETY_STOCK_DAYS
    target = demand_during_lead + safety_stock
    if stock_level >= target:
        return None
    priority = URGENT if demand_during_lead > stock_level else NORMAL
    return {
        'sku': sku,
        'order': round_up_order(target - stock_level),
        'priority': priority,
    }


def plan(stock, sales, lead=DEFAULT_LEAD_DAYS):
    """Build a restock plan for every SKU in ``stock``.

    Args:
        stock: dict mapping SKU to current non-negative quantity on hand.
        sales: dict mapping SKU to a sequence of daily sales figures.
        lead: supplier lead time in days; must be at least MIN_LEAD_DAYS.

    Returns:
        A list of order lines ``{'sku', 'order', 'priority'}``, with urgent
        lines first and each group in sorted SKU order.

    Raises:
        ValueError: if the lead time is too short or any stock is negative.
    """
    if lead < MIN_LEAD_DAYS:
        raise ValueError('bad lead time')
    urgent_lines = []
    normal_lines = []
    for sku in sorted(stock):
        stock_level = stock[sku]
        if stock_level < 0:
            raise ValueError('negative stock')
        avg_sales = average_daily_sales(sales.get(sku, []))
        line = build_order(sku, stock_level, avg_sales, lead)
        if line is None:
            continue
        if line['priority'] == URGENT:
            urgent_lines.append(line)
        else:
            normal_lines.append(line)
    return urgent_lines + normal_lines
