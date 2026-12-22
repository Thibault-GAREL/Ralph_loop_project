import unittest

from isbn import normalize, is_valid_isbn10, is_valid_isbn13, isbn10_to_13, isbn13_to_10


class TestHidden(unittest.TestCase):
    def test_convert_13_to_10_x(self):
        def scenario():
            return isbn13_to_10('978-0-8044-2957-3')
        self.assertEqual(scenario(), '080442957X')

    def test_isbn13_979(self):
        def scenario():
            return is_valid_isbn13('979-10-90636-07-1')
        self.assertEqual(scenario(), True)

    def test_979_cannot_convert(self):
        def scenario():
            return isbn13_to_10('9791090636071')
        with self.assertRaises(ValueError):
            scenario()

    def test_x_not_last(self):
        def scenario():
            return is_valid_isbn10('X306406152')
        self.assertEqual(scenario(), False)

    def test_type_error(self):
        def scenario():
            return is_valid_isbn10(306406152)
        with self.assertRaises(TypeError):
            scenario()

    def test_other_separator(self):
        def scenario():
            return is_valid_isbn10('0.306.40615.2')
        self.assertEqual(scenario(), False)
