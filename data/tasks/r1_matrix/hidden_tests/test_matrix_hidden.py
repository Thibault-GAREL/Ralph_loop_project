import unittest

from matrix import transpose, multiply, identity, trace, determinant, power


class TestHidden(unittest.TestCase):
    def test_determinant_negative(self):
        def scenario():
            return determinant([[2, 3], [4, 5]])
        self.assertEqual(scenario(), -2)

    def test_determinant_swap(self):
        def scenario():
            return determinant([[0, 1], [1, 0]])
        self.assertEqual(scenario(), -1)

    def test_power_zero(self):
        def scenario():
            return power([[2, 1], [0, 3]], 0)
        self.assertEqual(scenario(), [[1, 0], [0, 1]])

    def test_power_five(self):
        def scenario():
            return power([[1, 1], [1, 0]], 5)
        self.assertEqual(scenario(), [[8, 5], [5, 3]])

    def test_bool_element(self):
        def scenario():
            return determinant([[True, 0], [0, 1]])
        with self.assertRaises(TypeError):
            scenario()

    def test_input_not_modified(self):
        def scenario():
            m = [[0, 2, 1], [3, 1, 0], [1, 1, 1]]
            determinant(m)
            return m
        self.assertEqual(scenario(), [[0, 2, 1], [3, 1, 0], [1, 1, 1]])
