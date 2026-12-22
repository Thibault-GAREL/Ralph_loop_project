import unittest

from iban import is_valid_iban, format_iban, make_iban


class TestHidden(unittest.TestCase):
    def test_wrong_length(self):
        def scenario():
            return is_valid_iban('GB82WEST123456987654321')
        self.assertEqual(scenario(), False)

    def test_dash_invalid(self):
        def scenario():
            return is_valid_iban('GB82-WEST-1234-5698-7654-32')
        self.assertEqual(scenario(), False)

    def test_format_invalid(self):
        def scenario():
            return format_iban('GB83WEST12345698765432')
        with self.assertRaises(ValueError):
            scenario()

    def test_make_lowercase_country(self):
        def scenario():
            return make_iban('be', '539007547034')
        self.assertEqual(scenario(), 'BE68539007547034')

    def test_make_bad_length(self):
        def scenario():
            return make_iban('NL', '123')
        with self.assertRaises(ValueError):
            scenario()

    def test_non_string(self):
        def scenario():
            return is_valid_iban(None)
        with self.assertRaises(TypeError):
            scenario()
