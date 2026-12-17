import unittest

from schedule import conflicts


class TestHidden(unittest.TestCase):
    def test_back_to_back_same_room(self):
        def scenario():
            return conflicts([{'name': 'a', 'room': 1, 'start': 0, 'end': 60}, {'name': 'b', 'room': 1, 'start': 60, 'end': 90}])
        self.assertEqual(scenario(), [])

    def test_enough_travel_time(self):
        def scenario():
            return conflicts([{'name': 'a', 'room': 1, 'start': 0, 'end': 60, 'people': ['x']}, {'name': 'b', 'room': 2, 'start': 75, 'end': 90, 'people': ['x']}])
        self.assertEqual(scenario(), [])

    def test_single_bad_event(self):
        def scenario():
            return conflicts([{'name': 'a', 'room': 1, 'start': 5, 'end': 1}])
        with self.assertRaises(ValueError):
            scenario()

    def test_no_shared_people(self):
        def scenario():
            return conflicts([{'name': 'a', 'room': 1, 'start': 0, 'end': 60}, {'name': 'b', 'room': 2, 'start': 0, 'end': 60}])
        self.assertEqual(scenario(), [])
