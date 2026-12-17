import unittest

from schedule import conflicts


class TestVisible(unittest.TestCase):
    def test_same_room(self):
        def scenario():
            return conflicts([{'name': 'a', 'room': 1, 'start': 0, 'end': 60}, {'name': 'b', 'room': 1, 'start': 30, 'end': 90}])
        self.assertEqual(scenario(), [('a', 'b', 'room')])

    def test_shared_person(self):
        def scenario():
            return conflicts([{'name': 'b', 'room': 1, 'start': 0, 'end': 60, 'people': ['zoe']}, {'name': 'a', 'room': 2, 'start': 59, 'end': 90, 'people': ['zoe']}])
        self.assertEqual(scenario(), [('a', 'b', 'people')])

    def test_travel(self):
        def scenario():
            return conflicts([{'name': 'a', 'room': 1, 'start': 0, 'end': 60, 'people': ['x']}, {'name': 'b', 'room': 2, 'start': 70, 'end': 90, 'people': ['x']}])
        self.assertEqual(scenario(), [('a', 'b', 'travel')])

    def test_bad_event(self):
        def scenario():
            return conflicts([{'name': 'a', 'room': 1, 'start': 10, 'end': 10}, {'name': 'b', 'room': 1, 'start': 0, 'end': 5}])
        with self.assertRaises(ValueError):
            scenario()
