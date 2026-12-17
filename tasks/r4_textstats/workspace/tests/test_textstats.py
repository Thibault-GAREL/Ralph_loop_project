import unittest

from textstats import word_count, sentence_count, average_word_length, top_words


class TestVisible(unittest.TestCase):
    def test_word_count(self):
        def scenario():
            return word_count("Don't panic, it's only rock'n'roll.")
        self.assertEqual(scenario(), 5)

    def test_sentence_count(self):
        def scenario():
            return sentence_count('Wait... what?! Really.')
        self.assertEqual(scenario(), 3)

    def test_average_word_length(self):
        def scenario():
            return average_word_length('The cat sat on the mat')
        self.assertEqual(scenario(), 2.83)

    def test_top_words_tie(self):
        def scenario():
            return top_words('b a b a c', 2)
        self.assertEqual(scenario(), ['b', 'a'])
