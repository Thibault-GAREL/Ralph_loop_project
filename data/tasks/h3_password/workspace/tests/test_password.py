import unittest

from password import check


class TestVisible(unittest.TestCase):
    def test_weak_many_problems(self):
        def scenario():
            return check('aaapassword')
        self.assertEqual(scenario(), ('weak', ['too short', 'needs 3 kinds of characters', 'repeated characters', 'common word']))

    def test_ok(self):
        def scenario():
            return check('Correct-Horse1')
        self.assertEqual(scenario(), ('ok', []))

    def test_strong(self):
        def scenario():
            return check('Correct-Horse-Battery-9')
        self.assertEqual(scenario(), ('strong', []))

    def test_user_name(self):
        def scenario():
            return check('Bob-Builder-2026', user='bob')
        self.assertEqual(scenario(), ('weak', ['contains user name']))
