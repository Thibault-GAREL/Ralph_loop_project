Write `calendar_rooms.py` with a class `Calendar(rooms)` for one day of meeting rooms. `rooms` is a list of distinct non-empty `str` (else `ValueError`). Times are `int` minutes after midnight (a `bool` is never accepted).

- `book(room, start, end, who)` returns a booking id: `1` for the first successful booking, then `2`, `3`... (ids are never reused).
  Checks, in this order:
  1. `room` must exist, else `KeyError`.
  2. `start` and `end` must be `int`, `480 <= start < end <= 1200` (8:00 to 20:00), both multiples of 15, and `who` a non-empty `str`, else `ValueError`.
  3. the room must be free during `[start, end)`, else `RuntimeError`. Bookings that only touch (one ends when the other starts) do not overlap.
  4. `who` must not already have an overlapping booking in any room, else `RuntimeError`.
- `cancel(booking_id)` removes a booking, `KeyError` if it does not exist (or was already cancelled).
- `free_slots(room, length)`: `KeyError` for an unknown room, `length` must be an `int >= 15` and a multiple of 15 (else `ValueError`). Returns the maximal free intervals `(start, end)` of that room between 480 and 1200, in time order, keeping only those at least `length` minutes long.
- `bookings_of(who)`: list of `(booking_id, room, start, end)` for that person, sorted by start, then by room name.

The tests in `tests/` show the expected usage. Run them with `python3 -m unittest`.
