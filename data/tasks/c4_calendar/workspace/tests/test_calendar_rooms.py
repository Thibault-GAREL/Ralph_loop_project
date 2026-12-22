import unittest

from calendar_rooms import Calendar


class TestVisible(unittest.TestCase):
    def test_book_and_ids(self):
        def scenario():
            c = Calendar(['red', 'blue'])
            return [c.book('red', 540, 600, 'ana'), c.book('blue', 540, 600, 'bo')]
        self.assertEqual(scenario(), [1, 2])

    def test_room_busy(self):
        def scenario():
            c = Calendar(['red'])
            c.book('red', 540, 600, 'ana')
            c.book('red', 585, 615, 'bo')
        with self.assertRaises(RuntimeError):
            scenario()

    def test_touching_ok(self):
        def scenario():
            c = Calendar(['red'])
            c.book('red', 540, 600, 'ana')
            return c.book('red', 600, 660, 'ana')
        self.assertEqual(scenario(), 2)

    def test_free_slots(self):
        def scenario():
            c = Calendar(['red'])
            c.book('red', 540, 600, 'ana')
            c.book('red', 660, 720, 'bo')
            return c.free_slots('red', 60)
        self.assertEqual(scenario(), [(480, 540), (600, 660), (720, 1200)])

    def test_bad_quarter(self):
        def scenario():
            Calendar(['red']).book('red', 545, 600, 'ana')
        with self.assertRaises(ValueError):
            scenario()
