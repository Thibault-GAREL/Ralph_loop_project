# Plan: Stock in cost lots, built in five steps

- [ ] Step 1: receiving stock

Quantities and costs are `int` (a `bool` is never accepted). A `sku` is a non-empty `str`. Invalid arguments raise `ValueError`, in every method of the class.
`receive(sku, qty, unit_cost)`: `qty > 0`, `unit_cost >= 0` (cents). Adds a lot at the end (newest). If the newest existing lot of that sku has the same `unit_cost`, the quantity is added to it instead.
`stock(sku)`: units on hand (0 for an unknown sku).
`lots(sku)`: a new list of `(qty, unit_cost)` tuples, oldest first. Empty lots never appear.

- [ ] Step 2: shipping, oldest first

`ship(sku, qty)`: `qty > 0`. Removes `qty` units taking the oldest lots first (FIFO) and returns the total cost of the removed units. If the stock is smaller than `qty`, raise `RuntimeError` and change nothing.

- [ ] Step 3: write-offs, newest first

`write_off(sku, qty)`: like `ship`, but takes the newest lots first (damaged goods are the latest ones) and returns their cost.

- [ ] Step 4: stock value

`value(sku=None)`: total cost of the units on hand for one sku, or for all skus when `sku` is `None`.

- [ ] Step 5: minimum stock alerts

`set_minimum(sku, qty)`: `qty >= 0`, the minimum stock wanted for this sku (`0` removes it).
`alerts()`: sorted list of the skus whose stock is below their minimum.
