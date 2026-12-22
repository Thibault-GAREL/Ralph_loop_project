import unittest

from calendar_rooms import Calendar


class TestHidden(unittest.TestCase):
    def test_person_busy_other_room(self):
        def scenario():
            c = Calendar(['red', 'blue'])
            c.book('red', 540, 600, 'ana')
            c.book('blue', 570, 630, 'ana')
        with self.assertRaises(RuntimeError):
            scenario()

    def test_room_checked_before_values(self):
        def scenario():
            Calendar(['red']).book('green', 1, 0, '')
        with self.assertRaises(KeyError):
            scenario()

    def test_ids_not_reused(self):
        def scenario():
            c = Calendar(['red'])
            a = c.book('red', 480, 495, 'x')
            c.cancel(a)
            return c.book('red', 480, 495, 'x')
        self.assertEqual(scenario(), 2)

    def test_cancel_twice(self):
        def scenario():
            c = Calendar(['red'])
            c.cancel(c.book('red', 480, 495, 'x'))
            c.cancel(1)
        with self.assertRaises(KeyError):
            scenario()

    def test_bookings_sorted(self):
        def scenario():
            c = Calendar(['b', 'a'])
            c.book('b', 600, 615, 'x')
            c.book('b', 480, 495, 'y')
            c.book('a', 480, 495, 'z')
            return [c.bookings_of('x'), c.free_slots('b', 15)]
        self.assertEqual(scenario(), [[(1, 'b', 600, 615)], [(495, 600), (615, 1200)]])

    def test_whole_day_free(self):
        def scenario():
            return Calendar(['red']).free_slots('red', 720)
        self.assertEqual(scenario(), [(480, 1200)])

    def test_bad_length(self):
        def scenario():
            Calendar(['red']).free_slots('red', 20)
        with self.assertRaises(ValueError):
            scenario()
