import time
from collections import OrderedDict


def _check_capacity(capacity):
    if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity < 1:
        raise ValueError("capacity must be an int >= 1")


class Cache:
    def __init__(self, capacity, clock=time.monotonic):
        _check_capacity(capacity)
        self._capacity = capacity
        self._clock = clock
        self._data = OrderedDict()
        self._stats = {"hits": 0, "misses": 0, "evictions": 0, "expirations": 0}

    def _is_expired(self, key):
        expires = self._data[key][1]
        return expires is not None and self._clock() >= expires

    def _drop_if_expired(self, key):
        if key in self._data and self._is_expired(key):
            del self._data[key]
            self._stats["expirations"] += 1

    def _purge(self):
        for key in list(self._data):
            self._drop_if_expired(key)

    def _evict_until(self, size):
        while len(self._data) > size:
            self._data.popitem(last=False)
            self._stats["evictions"] += 1

    def put(self, key, value, ttl=None):
        if ttl is not None and (not isinstance(ttl, (int, float)) or isinstance(ttl, bool) or ttl <= 0):
            raise ValueError("ttl must be None or > 0")
        expires = None if ttl is None else self._clock() + ttl
        self._drop_if_expired(key)
        if key in self._data:
            self._data[key] = (value, expires)
            self._data.move_to_end(key)
            return
        if len(self._data) >= self._capacity:
            self._purge()
            self._evict_until(self._capacity - 1)
        self._data[key] = (value, expires)

    def get(self, key, default=None):
        self._drop_if_expired(key)
        if key not in self._data:
            self._stats["misses"] += 1
            return default
        self._stats["hits"] += 1
        self._data.move_to_end(key)
        return self._data[key][0]

    def peek(self, key):
        self._drop_if_expired(key)
        if key in self._data:
            self._data.move_to_end(key)
        return self._data[key][0] if key in self._data else None

    def delete(self, key):
        self._drop_if_expired(key)
        if key in self._data:
            del self._data[key]
            return True
        return False

    def keys(self):
        return [key for key in self._data if not self._is_expired(key)]

    def __len__(self):
        return len(self.keys())

    def resize(self, capacity):
        _check_capacity(capacity)
        self._capacity = capacity
        if len(self._data) > capacity:
            self._purge()
            self._evict_until(capacity)

    def stats(self):
        return dict(self._stats)
