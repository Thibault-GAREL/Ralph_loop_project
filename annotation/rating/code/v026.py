"""Restocking planner: works out how much of each SKU to reorder.

The rule of thumb is simple. Keep enough stock on hand to cover the lead
time plus a safety buffer, both measured in days of average sales. When
stock falls short, order the gap, rounded up to a whole pack size. A SKU
is "urgent" when stock will run out before a reorder could arrive.
"""

DEFAULT_LEAD_DAYS = 7      # days between placing an order and receiving it
HISTORY_WINDOW_DAYS = 28   # only the most recent sales days are averaged
SAFETY_STOCK_DAYS = 3      # buffer, in days of average sales, kept on hand
MIN_ORDER_QTY = 5          # smallest order we will place
ORDER_MULTIPLE = 5         # orders are rounded up to a multiple of this

URGENT = 'urgent'
NORMAL = 'normal'


def _validate_lead(lead):
    """Raise ValueError if the lead time is less than one day."""
    if lead < 1:
        raise ValueError('bad lead time')


def _average_daily_sales(history):
    """Return the mean of the most recent sales days, or 0 if there are none."""
    if len(history) == 0:
        return 0
    if len(history) > HISTORY_WINDOW_DAYS:
        history = history[-HISTORY_WINDOW_DAYS:]
    total = 0
    for units in history:
        total = total + units
    return total / len(history)


def _round_up(value):
    """Round a positive number up to the next whole number."""
    return int(value) + (1 if value != int(value) else 0)


def _order_quantity(shortfall):
    """Turn a shortfall into an order: at least MIN_ORDER_QTY, a multiple of ORDER_MULTIPLE."""
    quantity = max(_round_up(shortfall), MIN_ORDER_QTY)
    remainder = quantity % ORDER_MULTIPLE
    if remainder != 0:
        quantity += ORDER_MULTIPLE - remainder
    return quantity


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
        lead_demand = avg * lead
        target = lead_demand + avg * SAFETY_STOCK_DAYS
        if on_hand < target:
            lines.append({
                'sku': sku,
                'order': _order_quantity(target - on_hand),
                'priority': URGENT if lead_demand > on_hand else NORMAL,
            })
    urgent = [line for line in lines if line['priority'] == URGENT]
    normal = [line for line in lines if line['priority'] != URGENT]
    return urgent + normal
