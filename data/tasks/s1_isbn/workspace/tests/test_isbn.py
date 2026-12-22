import unittest

from isbn import normalize, is_valid_isbn10, is_valid_isbn13, isbn10_to_13, isbn13_to_10


class TestVisible(unittest.TestCase):
    def test_valid_isbn10(self):
        def scenario():
            return is_valid_isbn10('0-306-40615-2')
        self.assertEqual(scenario(), True)

    def test_isbn10_with_x(self):
        def scenario():
            return is_valid_isbn10('0-8044-2957-x')
        self.assertEqual(scenario(), True)

    def test_convert_10_to_13(self):
        def scenario():
            return isbn10_to_13('0306406152')
        self.assertEqual(scenario(), '9780306406157')

    def test_invalid_checksum(self):
        def scenario():
            return is_valid_isbn13('978-0-306-40615-8')
        self.assertEqual(scenario(), False)
