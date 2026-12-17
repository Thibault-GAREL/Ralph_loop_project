import unittest

from textstats import word_count, sentence_count, average_word_length, top_words


class TestHidden(unittest.TestCase):
    def test_quoted_apostrophes(self):
        def scenario():
            return word_count("'quoted' words")
        self.assertEqual(scenario(), 2)

    def test_trailing_sentence(self):
        def scenario():
            return sentence_count('One. Two three')
        self.assertEqual(scenario(), 2)

    def test_tie_other_text(self):
        def scenario():
            return top_words('z y z y x', 1)
        self.assertEqual(scenario(), ['y'])

    def test_k_larger(self):
        def scenario():
            return top_words('Hello hello world', 5)
        self.assertEqual(scenario(), ['hello', 'world'])

    def test_negative_k(self):
        def scenario():
            return top_words('a', -1)
        with self.assertRaises(ValueError):
            scenario()

    def test_empty_average(self):
        def scenario():
            return average_word_length('...')
        self.assertEqual(scenario(), 0.0)
