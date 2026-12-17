import sys
import time

_MISSING = object()


class KVStore:
    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._data = {}            # key -> (value, expires_at or None)
        self._undo = []            # one dict per open transaction: key -> previous entry or _MISSING

    def _alive(self, key):
        entry = self._data.get(key)
        if entry is None:
            return None
        value, expires = entry
        return None if expires is not None and self._clock() >= expires else entry

    def _remember(self, key):
        if self._undo and key not in self._undo[-1]:
            self._undo[-1][key] = self._data.get(key, _MISSING)

    def set(self, key, value, ttl=None):
        self._remember(key)
        self._data[key] = (value, None if ttl is None else self._clock() + ttl)

    def get(self, key):
        entry = self._alive(key)
        return None if entry is None else entry[0]

    def delete(self, key):
        if self._alive(key) is None:
            return False
        self._remember(key)
        self._data.pop(key)
        return True

    def count(self, value):
        return sum(1 for key in list(self._data) if (e := self._alive(key)) is not None and e[0] == value)

    def begin(self):
        self._undo.append({})

    def rollback(self):
        if not self._undo:
            raise RuntimeError("no transaction")
        for key, previous in self._undo.pop().items():
            if previous is _MISSING:
                self._data.pop(key, None)
            else:
                self._data[key] = (previous[0], None)

    def commit(self):
        if not self._undo:
            raise RuntimeError("no transaction")
        changes = self._undo.pop()
        if self._undo:
            for key, previous in changes.items():
                self._undo[-1].setdefault(key, previous)


def main():
    store = KVStore()
    for line in sys.stdin:
        parts = line.split()
        if not parts:
            continue
        command, args = parts[0].upper(), parts[1:]
        if command == "END":
            break
        if command == "SET":
            store.set(args[0], args[1], float(args[2]) if len(args) > 2 else None)
        elif command == "GET":
            value = store.get(args[0])
            print("NULL" if value is None else value)
        elif command == "DELETE":
            store.delete(args[0])
        elif command == "COUNT":
            print(store.count(args[0]))
        elif command == "BEGIN":
            store.begin()
        elif command in ("ROLLBACK", "COMMIT"):
            try:
                store.rollback() if command == "ROLLBACK" else store.commit()
            except RuntimeError:
                print("NO TRANSACTION")


if __name__ == "__main__":
    main()
