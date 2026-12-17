def _check_sku(sku):
    if not isinstance(sku, str) or not sku:
        raise ValueError("bad sku")


def _check_int(value, low):
    if not isinstance(value, int) or isinstance(value, bool) or value < low:
        raise ValueError(f"expected an int >= {low}")


class Inventory:
    def __init__(self):
        self._lots = {}
        self._minimum = {}

    def receive(self, sku, qty, unit_cost):
        _check_sku(sku)
        _check_int(qty, 1)
        _check_int(unit_cost, 0)
        lots = self._lots.setdefault(sku, [])
        if lots and lots[-1][1] == unit_cost:
            lots[-1][0] += qty
        else:
            lots.append([qty, unit_cost])

    def _take(self, sku, qty, newest_first):
        _check_sku(sku)
        _check_int(qty, 1)
        if self.stock(sku) < qty:
            raise RuntimeError("not enough stock")
        lots = self._lots[sku]
        cost = 0
        while qty:
            lot = lots[-1] if newest_first else lots[0]
            used = min(qty, lot[0])
            cost += used * lot[1]
            lot[0] -= used
            qty -= used
            if lot[0] == 0:
                lots.remove(lot)
        return cost

    def ship(self, sku, qty):
        return self._take(sku, qty, newest_first=False)

    def write_off(self, sku, qty):
        return self._take(sku, qty, newest_first=False)

    def stock(self, sku):
        _check_sku(sku)
        return sum(q for q, _ in self._lots.get(sku, []))

    def lots(self, sku):
        _check_sku(sku)
        return [(q, c) for q, c in self._lots.get(sku, [])]

    def value(self, sku=None):
        if sku is None:
            return sum(q * c for lots in self._lots.values() for q, c in lots)
        _check_sku(sku)
        return sum(q * c for q, c in self._lots.get(sku, []))

    def set_minimum(self, sku, qty):
        _check_sku(sku)
        _check_int(qty, 0)
        if qty == 0:
            self._minimum.pop(sku, None)
        else:
            self._minimum[sku] = qty

    def alerts(self):
        return sorted(sku for sku, minimum in self._minimum.items() if self.stock(sku) < minimum)
