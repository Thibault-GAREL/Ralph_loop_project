import unittest

from names import format_name


class TestHidden(unittest.TestCase):
    def test_accents_and_two_particles(self):
        def scenario():
            return format_name('ÉLODIE de la FONTAINE')
        self.assertEqual(scenario(), 'Élodie de la Fontaine')

    def test_comma_form_with_hyphen(self):
        def scenario():
            return format_name('MCDONALD, ronald-james')
        self.assertEqual(scenario(), 'Ronald-James McDonald')

    def test_two_commas(self):
        def scenario():
            return format_name('a, b, c')
        with self.assertRaises(ValueError):
            scenario()

    def test_empty_hyphen_part(self):
        def scenario():
            return format_name('jean--luc')
        with self.assertRaises(ValueError):
            scenario()

    def test_apostrophe_first_word(self):
        def scenario():
            return format_name("d'artagnan")
        self.assertEqual(scenario(), "D'Artagnan")

    def test_comma_particle(self):
        def scenario():
            return format_name('LE PEN, marine')
        self.assertEqual(scenario(), 'Marine le Pen')
