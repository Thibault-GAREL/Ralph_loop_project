import unittest

from matrix import transpose, multiply, identity, trace, determinant, power


class TestVisible(unittest.TestCase):
    def test_transpose(self):
        def scenario():
            return transpose([[1, 2, 3], [4, 5, 6]])
        self.assertEqual(scenario(), [[1, 4], [2, 5], [3, 6]])

    def test_multiply(self):
        def scenario():
            return multiply([[1, 2], [3, 4]], [[5], [6]])
        self.assertEqual(scenario(), [[17], [39]])

    def test_determinant_2x2(self):
        def scenario():
            return determinant([[1, 2], [3, 4]])
        self.assertEqual(scenario(), 2)

    def test_determinant_3x3(self):
        def scenario():
            return determinant([[2, 0, 1], [1, 3, 2], [1, 1, 4]])
        self.assertEqual(scenario(), 18)

    def test_ragged(self):
        def scenario():
            return trace([[1, 2], [3]])
        with self.assertRaises(ValueError):
            scenario()
