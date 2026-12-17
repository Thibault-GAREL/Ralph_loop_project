DAY_START, DAY_END, STEP = 480, 1200, 15


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


class Calendar:
    def __init__(self, rooms):
        if not isinstance(rooms, list) or len(set(rooms)) != len(rooms) or not all(isinstance(r, str) and r for r in rooms):
            raise ValueError("rooms must be distinct non-empty strings")
        self._rooms = list(rooms)
        self._bookings = {}
        self._next_id = 1

    def _room(self, room):
        if room not in self._rooms:
            raise KeyError(room)

    def book(self, room, start, end, who):
        self._room(room)
        if not (_is_int(start) and _is_int(end) and DAY_START <= start < end <= DAY_END
                and start % STEP == 0 and end % STEP == 0 and isinstance(who, str) and who):
            raise ValueError("bad booking")
        for b_room, b_start, b_end, b_who in self._bookings.values():
            if b_room == room and b_start < end and start < b_end:
                raise RuntimeError("room busy")
        for b_room, b_start, b_end, b_who in self._bookings.values():
            if b_who == who and b_start <= end and start <= b_end:
                raise RuntimeError("person busy")
        booking_id = self._next_id
        self._next_id += 1
        self._bookings[booking_id] = (room, start, end, who)
        return booking_id

    def cancel(self, booking_id):
        if booking_id not in self._bookings:
            raise KeyError(booking_id)
        del self._bookings[booking_id]

    def free_slots(self, room, length):
        self._room(room)
        if not _is_int(length) or length < STEP or length % STEP:
            raise ValueError("bad length")
        busy = sorted((s, e) for r, s, e, _ in self._bookings.values() if r == room)
        slots, cursor = [], DAY_START
        for start, end in busy + [(DAY_END, DAY_END)]:
            if start - cursor >= length:
                slots.append((cursor, start))
            cursor = max(cursor, end)
        return slots

    def bookings_of(self, who):
        mine = [(i, r, s, e) for i, (r, s, e, w) in self._bookings.items() if w == who]
        return sorted(mine, key=lambda b: (b[2], b[1]))
