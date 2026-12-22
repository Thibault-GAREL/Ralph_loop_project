import unittest

from slug import slugify


class TestHidden(unittest.TestCase):
    def test_dashes_trimmed(self):
        def scenario():
            return slugify('  --Déjà vu--  ')
        self.assertEqual(scenario(), 'deja-vu')

    def test_symbols(self):
        def scenario():
            return slugify('C++ & C#')
        self.assertEqual(scenario(), 'c-and-c')

    def test_inner_apostrophes(self):
        def scenario():
            return slugify("Rock'n'Roll")
        self.assertEqual(scenario(), 'rocknroll')

    def test_percent_and_cedilla(self):
        def scenario():
            return slugify('Ça marche à 100 %')
        self.assertEqual(scenario(), 'ca-marche-a-100')

    def test_exactly_forty(self):
        def scenario():
            return slugify('aaaaaaaaaa bbbbbbbbbb cccccccccc ddddddddd and more')
        self.assertEqual(scenario(), 'aaaaaaaaaa-bbbbbbbbbb-cccccccccc')

    def test_empty(self):
        def scenario():
            return slugify('')
        self.assertEqual(scenario(), 'untitled')
