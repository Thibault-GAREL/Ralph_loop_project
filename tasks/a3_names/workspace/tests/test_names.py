import unittest

from names import format_name


class TestVisible(unittest.TestCase):
    def test_spaces_and_hyphen(self):
        def scenario():
            return format_name('  jean-PIERRE   dupont ')
        self.assertEqual(scenario(), 'Jean-Pierre Dupont')

    def test_particle_lowercase(self):
        def scenario():
            return format_name('ludwig VAN beethoven')
        self.assertEqual(scenario(), 'Ludwig van Beethoven')

    def test_particle_first_word(self):
        def scenario():
            return format_name('van halen')
        self.assertEqual(scenario(), 'Van Halen')

    def test_last_comma_first(self):
        def scenario():
            return format_name('DE GAULLE, charles')
        self.assertEqual(scenario(), 'Charles de Gaulle')

    def test_apostrophe(self):
        def scenario():
            return format_name("shaquille o'neal")
        self.assertEqual(scenario(), "Shaquille O'Neal")

    def test_mc_prefix(self):
        def scenario():
            return format_name('ronald mcdonald')
        self.assertEqual(scenario(), 'Ronald McDonald')

    def test_blank(self):
        def scenario():
            return format_name('   ')
        with self.assertRaises(ValueError):
            scenario()

    def test_digits_rejected(self):
        def scenario():
            return format_name('john smith3')
        with self.assertRaises(ValueError):
            scenario()
