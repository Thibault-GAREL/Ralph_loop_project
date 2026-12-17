import unittest

from iban import is_valid_iban, format_iban, make_iban


class TestVisible(unittest.TestCase):
    def test_valid_gb(self):
        def scenario():
            return is_valid_iban('GB82 WEST 1234 5698 7654 32')
        self.assertEqual(scenario(), True)

    def test_format_lowercase(self):
        def scenario():
            return format_iban('gb82west12345698765432')
        self.assertEqual(scenario(), 'GB82 WEST 1234 5698 7654 32')

    def test_make_de(self):
        def scenario():
            return make_iban('DE', '370400440532013000')
        self.assertEqual(scenario(), 'DE89370400440532013000')

    def test_unknown_country(self):
        def scenario():
            return is_valid_iban('US64SVBKUS6S3300958879')
        self.assertEqual(scenario(), False)
