"""Restock plan: order enough to cover the lead time plus a safety margin, urgent orders first."""

import math

SALES_WINDOW_DAYS = 28
SAFETY_DAYS = 3
MIN_ORDER = 5
ORDER_MULTIPLE = 5


def daily_average(history):
    """Return the mean daily sales over the most recent window, 0 without history."""
    recent = history[-SALES_WINDOW_DAYS:]
    return sum(recent) / len(recent) if recent else 0


def order_size(shortfall):
    """Return the shortfall rounded up to a whole unit, then to the order minimum and multiple."""
    units = max(math.ceil(shortfall), MIN_ORDER)
    return units + (-units % ORDER_MULTIPLE)


def plan_item(sku, on_hand, history, lead):
    """Return the order for one item, or None when its stock is enough."""
    if on_hand < 0:
        raise ValueError("negative stock")
    average = daily_average(history)
    lead_need = average * lead
    target = lead_need + average * SAFETY_DAYS
    if on_hand >= target:
        return None
    priority = "urgent" if lead_need > on_hand else "normal"
    return {"sku": sku, "order": order_size(target - on_hand), "priority": priority}


def plan(stock, sales, lead=7):
    """Return the orders to place, urgent ones first, each group sorted by sku."""
    if lead < 1:
        raise ValueError("bad lead time")
    orders = [plan_item(sku, stock[sku], sales.get(sku, []), lead) for sku in sorted(stock)]
    orders = [order for order in orders if order]
    urgent = [order for order in orders if order["priority"] == "urgent"]
    return urgent + [order for order in orders if order["priority"] != "urgent"]
