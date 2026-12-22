import unittest

from slug import slugify


class TestVisible(unittest.TestCase):
    def test_lowercase_and_punctuation(self):
        def scenario():
            return slugify('Hello, World!')
        self.assertEqual(scenario(), 'hello-world')

    def test_accents(self):
        def scenario():
            return slugify('Crème Brûlée à Paris')
        self.assertEqual(scenario(), 'creme-brulee-a-paris')

    def test_ampersand(self):
        def scenario():
            return slugify('Tom & Jerry')
        self.assertEqual(scenario(), 'tom-and-jerry')

    def test_apostrophes_removed(self):
        def scenario():
            return slugify('L\'été de l’an 2000')
        self.assertEqual(scenario(), 'lete-de-lan-2000')

    def test_nothing_left(self):
        def scenario():
            return slugify('!!!')
        self.assertEqual(scenario(), 'untitled')

    def test_cut_at_word_boundary(self):
        def scenario():
            return slugify('The quick brown fox jumps over the lazy dog again and again')
        self.assertEqual(scenario(), 'the-quick-brown-fox-jumps-over-the-lazy')

    def test_one_huge_word(self):
        def scenario():
            return slugify('x' * 45)
        self.assertEqual(scenario(), 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx')
