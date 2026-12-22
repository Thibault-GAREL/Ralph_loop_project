# Plan: Order matching engine, built in five steps

- [ ] Step 1: resting limit orders

`submit(side, qty, price=None)` returns `(order_id, trades)`. `side` is `"buy"` or `"sell"`, `qty` an `int > 0`, `price` an `int > 0` (a limit order) or `None` (a market order, see a later step). Invalid arguments raise `ValueError` (a `bool` is not an `int`). Order ids are `1, 2, 3...` in submission order.
A limit order that does not cross the other side rests in the book and gives no trade.
`best_bid()` and `best_ask()` return the best resting price (highest buy, lowest sell) or `None`.

- [ ] Step 2: depth of the book

`depth(side)` returns a list of `(price, total_qty)` for the resting orders of that side, best price first (highest for `"buy"`, lowest for `"sell"`). Invalid side: `ValueError`.

- [ ] Step 3: matching limit orders

An incoming buy order matches resting sell orders from the lowest price up, an incoming sell order matches resting buy orders from the highest price down. At the same price, the oldest resting order comes first. A limit order only matches prices at least as good as its own price (a buy at 100 takes asks <= 100, a sell at 100 takes bids >= 100). Each fill produces a trade `(buy_order_id, sell_order_id, price, qty)` at the resting order's price, in the order the fills happen.
After matching, the rest of a limit order rests in the book (keeping its arrival time for priority). A partially filled resting order keeps its priority.

- [ ] Step 4: market orders

A market order (`price=None`) matches like a limit order with no price limit. The rest of a market order is cancelled, it never rests. Market orders also take an order id.

- [ ] Step 5: cancelling

`cancel(order_id)` removes a resting order and returns `True`, or returns `False` if it is not resting (unknown, filled, cancelled or a market order).
