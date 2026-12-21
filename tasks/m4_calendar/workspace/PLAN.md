# Plan: Meeting room bookings, built in six steps

- [ ] Step 1: rooms and simple bookings

`Calendar(rooms)`: `rooms` is a list of distinct non-empty `str` (else `ValueError`). Times are `int` minutes after midnight (a `bool` is never accepted).
`book(room, start, end, who)` returns a booking id: `1` for the first successful booking, then `2`, `3`... Checks, in this order:
1. `room` must exist, else `KeyError`.
2. `start` and `end` must be `int`, `480 <= start < end <= 1200` (8:00 to 20:00), both multiples of 15, and `who` a non-empty `str`, else `ValueError`.

- [ ] Step 2: a room holds one booking at a time

Third check of `book`: the room must be free during `[start, end)`, else `RuntimeError`. Bookings that only touch (one ends when the other starts) do not overlap. A failed booking takes no id.

- [ ] Step 3: a person is in one place at a time

Fourth check of `book`: `who` must not already have an overlapping booking in any room, else `RuntimeError`. Touching bookings do not overlap.

- [ ] Step 4: cancelling

`cancel(booking_id)` removes a booking, `KeyError` if it does not exist (or was already cancelled). Ids are never reused.

- [ ] Step 5: free slots

`free_slots(room, length)`: `KeyError` for an unknown room, `length` must be an `int >= 15` and a multiple of 15 (else `ValueError`). Returns the maximal free intervals `(start, end)` of that room between 480 and 1200, in time order, keeping only those at least `length` minutes long.

- [ ] Step 6: bookings of a person

`bookings_of(who)`: list of `(booking_id, room, start, end)` for that person, sorted by start, then by room name.
