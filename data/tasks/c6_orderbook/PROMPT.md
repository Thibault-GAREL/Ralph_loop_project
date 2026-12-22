Write `orderbook.py` with a class `OrderBook`, a matching engine for one product.

- `submit(side, qty, price=None)` returns `(order_id, trades)`. `side` is `"buy"` or `"sell"`, `qty` an `int > 0`, `price` an `int > 0` (a limit order) or `None` (a market order). Invalid arguments raise `ValueError` (a `bool` is not an `int`). Order ids are `1, 2, 3...` in submission order, also for market orders.
- Matching: an incoming buy order matches resting sell orders from the lowest price up, an incoming sell order matches resting buy orders from the highest price down. At the same price, the oldest resting order comes first. A limit order only matches prices at least as good as its own price (a buy at 100 takes asks <= 100, a sell at 100 takes bids >= 100). Each fill produces a trade `(buy_order_id, sell_order_id, price, qty)` at the resting order's price, in the order the fills happen.
- After matching, the rest of a limit order rests in the book (keeping its arrival time for priority), the rest of a market order is cancelled. A partially filled resting order keeps its priority.
- `cancel(order_id)` removes a resting order and returns `True`, or returns `False` if it is not resting (unknown, filled, cancelled or a market order).
- `best_bid()` and `best_ask()` return the best resting price or `None`.
- `depth(side)` returns a list of `(price, total_qty)` for the resting orders of that side, best price first (highest for `"buy"`, lowest for `"sell"`). Invalid side: `ValueError`.

The tests in `tests/` show the expected usage. Run them with `python3 -m unittest`.
