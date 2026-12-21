import unittest

from calendar_rooms import Calendar


class TestHidden(unittest.TestCase):
    def test_step1_room_checked_before_values(self):
        def scenario():
            Calendar(['red']).book('green', 1, 0, '')
        with self.assertRaises(KeyError):
            scenario()

    def test_step1_duplicate_rooms(self):
        def scenario():
            Calendar(['red', 'red'])
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_failed_takes_no_id(self):
        def scenario():
            c = Calendar(['red'])
            c.book('red', 540, 600, 'ana')
            try:
                c.book('red', 540, 555, 'bo')
            except RuntimeError:
                pass
            return c.book('red', 600, 615, 'bo')
        self.assertEqual(scenario(), 2)

    def test_step3_person_touching_ok(self):
        def scenario():
            c = Calendar(['red', 'blue'])
            c.book('red', 540, 600, 'ana')
            return c.book('blue', 600, 630, 'ana')
        self.assertEqual(scenario(), 2)

    def test_step4_ids_not_reused(self):
        def scenario():
            c = Calendar(['red'])
            a = c.book('red', 480, 495, 'x')
            c.cancel(a)
            return c.book('red', 480, 495, 'x')
        self.assertEqual(scenario(), 2)

    def test_step4_cancel_twice(self):
        def scenario():
            c = Calendar(['red'])
            c.cancel(c.book('red', 480, 495, 'x'))
            c.cancel(1)
        with self.assertRaises(KeyError):
            scenario()

    def test_step5_whole_day_free(self):
        def scenario():
            return Calendar(['red']).free_slots('red', 720)
        self.assertEqual(scenario(), [(480, 1200)])

    def test_step5_bad_length(self):
        def scenario():
            Calendar(['red']).free_slots('red', 20)
        with self.assertRaises(ValueError):
            scenario()

    def test_step6_bookings_sorted(self):
        def scenario():
            c = Calendar(['b', 'a'])
            c.book('b', 600, 615, 'x')
            c.book('b', 480, 495, 'y')
            c.book('a', 480, 495, 'z')
            return [c.bookings_of('x'), c.free_slots('b', 15)]
        self.assertEqual(scenario(), [[(1, 'b', 600, 615)], [(495, 600), (615, 1200)]])

    def test_step6_nobody(self):
        def scenario():
            return Calendar(['a']).bookings_of('ghost')
        self.assertEqual(scenario(), [])
