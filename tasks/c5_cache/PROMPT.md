Write `lru.py` with a class `Cache(capacity, clock=time.monotonic)`, a least-recently-used cache whose entries can expire. `capacity` is an `int >= 1` (a `bool` is not accepted, else `ValueError`). `clock()` returns the current time in seconds.

An entry put with `ttl` expires at `clock() + ttl` (at that exact time it is already expired). `ttl` is `None` (never expires) or an `int` or `float` greater than 0 (else `ValueError`). An expired entry behaves as absent everywhere.

- `put(key, value, ttl=None)`: if the key holds a live entry, replace its value and expiry and make it the most recent. Otherwise (missing or expired key, an expired one is first removed): if the cache already holds `capacity` entries (expired ones included), first remove every expired entry, then, if it is still full, evict the least recently used entry. Then insert the new entry as the most recent.
- `get(key, default=None)`: returns the value and makes it the most recent (a hit), or returns `default` (a miss).
- `peek(key)`: returns the value or `None`, without changing recency or hits and misses.
- `delete(key)`: removes the key, returns `True` if a live entry was removed, `False` otherwise.
- `keys()`: list of the live keys from least to most recently used.
- `len(cache)`: number of live entries.
- `resize(capacity)`: same rule as the constructor. If more entries than the new capacity remain, first remove every expired entry, then evict least recently used entries until the size fits.
- `stats()`: a new dict `{"hits", "misses", "evictions", "expirations"}`. `expirations` counts expired entries removed by `get`, `peek`, `put`, `delete` and `resize`. `keys()` and `len()` never remove anything and change no counter.

The tests in `tests/` show the expected usage. Run them with `python3 -m unittest`.
