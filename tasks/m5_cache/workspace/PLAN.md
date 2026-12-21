# Plan: LRU cache with expiry and statistics, built in five steps

- [ ] Step 1: least recently used cache

`capacity` is an `int >= 1` (a `bool` is not accepted, else `ValueError`).
`put(key, value)`: if the key is present, replace its value and make it the most recent. Otherwise, if the cache is full, evict the least recently used entry, then insert the new entry as the most recent.
`get(key, default=None)`: returns the value and makes it the most recent, or returns `default`.
`keys()`: list of the keys from least to most recently used. `len(cache)`: number of entries.

- [ ] Step 2: peek and delete

`peek(key)`: returns the value or `None`, without changing recency.
`delete(key)`: removes the key, returns `True` if an entry was removed, `False` otherwise.

- [ ] Step 3: expiry

`clock()` returns the current time in seconds. An entry put with `put(key, value, ttl)` expires at `clock() + ttl` (at that exact time it is already expired). `ttl` is `None` (never expires) or an `int` or `float` greater than 0 (else `ValueError`). An expired entry behaves as absent everywhere.
`put` on a key that holds a live entry replaces its value and expiry. Otherwise (missing or expired key, an expired one is first removed): if the cache already holds `capacity` entries (expired ones included), first remove every expired entry, then, if it is still full, evict the least recently used entry.
`keys()` lists the live keys, `len(cache)` counts the live entries, and neither removes anything.

- [ ] Step 4: resize

`resize(capacity)`: same rule as the constructor. If more entries than the new capacity remain, first remove every expired entry, then evict least recently used entries until the size fits.

- [ ] Step 5: statistics

`stats()`: a new dict `{"hits", "misses", "evictions", "expirations"}`. A `get` that finds a live entry is a hit, else a miss (`peek` changes no counter). `evictions` counts least recently used entries removed by `put` and `resize`. `expirations` counts expired entries removed by `get`, `peek`, `put`, `delete` and `resize`. `keys()` and `len()` never remove anything and change no counter.
