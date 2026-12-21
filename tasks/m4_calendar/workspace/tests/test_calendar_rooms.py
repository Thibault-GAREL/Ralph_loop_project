import unittest

from calendar_rooms import Calendar


class TestVisible(unittest.TestCase):
    def test_step1_book_and_ids(self):
        def scenario():
            c = Calendar(['red', 'blue'])
            return [c.book('red', 540, 600, 'ana'), c.book('blue', 540, 600, 'bo')]
        self.assertEqual(scenario(), [1, 2])

    def test_step1_bad_quarter(self):
        def scenario():
            Calendar(['red']).book('red', 545, 600, 'ana')
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_room_busy(self):
        def scenario():
            c = Calendar(['red'])
            c.book('red', 540, 600, 'ana')
            c.book('red', 585, 615, 'bo')
        with self.assertRaises(RuntimeError):
            scenario()

    def test_step2_touching_ok(self):
        def scenario():
            c = Calendar(['red'])
            c.book('red', 540, 600, 'ana')
            return c.book('red', 600, 660, 'bo')
        self.assertEqual(scenario(), 2)

    def test_step3_person_busy(self):
        def scenario():
            c = Calendar(['red', 'blue'])
            c.book('red', 540, 600, 'ana')
            c.book('blue', 570, 630, 'ana')
        with self.assertRaises(RuntimeError):
            scenario()

    def test_step4_cancel_frees_room(self):
        def scenario():
            c = Calendar(['red'])
            a = c.book('red', 540, 600, 'ana')
            c.cancel(a)
            return c.book('red', 540, 600, 'bo')
        self.assertEqual(scenario(), 2)

    def test_step5_free_slots(self):
        def scenario():
            c = Calendar(['red'])
            c.book('red', 540, 600, 'ana')
            c.book('red', 660, 720, 'bo')
            return c.free_slots('red', 60)
        self.assertEqual(scenario(), [(480, 540), (600, 660), (720, 1200)])

    def test_step6_bookings_of(self):
        def scenario():
            c = Calendar(['red', 'blue'])
            c.book('red', 600, 615, 'x')
            c.book('blue', 480, 495, 'x')
            return c.bookings_of('x')
        self.assertEqual(scenario(), [(2, 'blue', 480, 495), (1, 'red', 600, 615)])
