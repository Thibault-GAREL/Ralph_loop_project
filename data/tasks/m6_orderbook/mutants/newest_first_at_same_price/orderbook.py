def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


class OrderBook:
    def __init__(self):
        self._next_id = 1
        self._resting = {"buy": [], "sell": []}   # [order_id, price, qty], kept in arrival order

    def _best(self, side):
        orders = self._resting[side]
        if not orders:
            return None
        if side == "buy":
            return max(orders, key=lambda o: (o[1], -o[0]))
        return min(orders, key=lambda o: (o[1], -o[0]))

    def submit(self, side, qty, price=None):
        if side not in ("buy", "sell") or not _is_int(qty) or qty <= 0:
            raise ValueError("bad order")
        if price is not None and (not _is_int(price) or price <= 0):
            raise ValueError("bad price")
        order_id = self._next_id
        self._next_id += 1
        other = "sell" if side == "buy" else "buy"
        trades = []
        while qty:
            best = self._best(other)
            if best is None:
                break
            if price is not None and (best[1] > price if side == "buy" else best[1] < price):
                break
            fill = min(qty, best[2])
            buyer, seller = (order_id, best[0]) if side == "buy" else (best[0], order_id)
            trades.append((buyer, seller, best[1], fill))
            best[2] -= fill
            qty -= fill
            if best[2] == 0:
                self._resting[other].remove(best)
        if qty and price is not None:
            self._resting[side].append([order_id, price, qty])
        return order_id, trades

    def cancel(self, order_id):
        for orders in self._resting.values():
            for order in orders:
                if order[0] == order_id:
                    orders.remove(order)
                    return True
        return False

    def best_bid(self):
        best = self._best("buy")
        return None if best is None else best[1]

    def best_ask(self):
        best = self._best("sell")
        return None if best is None else best[1]

    def depth(self, side):
        if side not in ("buy", "sell"):
            raise ValueError("bad side")
        totals = {}
        for _, price, qty in self._resting[side]:
            totals[price] = totals.get(price, 0) + qty
        return sorted(totals.items(), key=lambda item: -item[0] if side == "buy" else item[0])
