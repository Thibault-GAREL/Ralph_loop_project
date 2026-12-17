import unittest

from sheet import Sheet


class TestVisible(unittest.TestCase):
    def test_precedence(self):
        def scenario():
            s = Sheet()
            s.set('A1', '2')
            s.set('B1', '=A1 + 3 * 4')
            return s.get('B1')
        self.assertEqual(scenario(), 14)

    def test_sum_range(self):
        def scenario():
            s = Sheet()
            for k, v in enumerate(['1', '2', '3.5'], 1):
                s.set(f'A{k}', v)
            s.set('B1', '=SUM(A1:A3)')
            return s.get('B1')
        self.assertEqual(scenario(), 6.5)

    def test_division_by_zero(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=1 / (B1 - B1)')
            return s.get('A1')
        self.assertEqual(scenario(), '#DIV/0!')

    def test_cycle(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=B1 + 1')
            s.set('B1', '=A1')
            return [s.get('A1'), s.get('B1')]
        self.assertEqual(scenario(), ['#CYCLE!', '#CYCLE!'])

    def test_syntax_error(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=2 + * 3')
        with self.assertRaises(ValueError):
            scenario()

    def test_empty_cell(self):
        def scenario():
            return Sheet().get('C9')
        self.assertEqual(scenario(), None)
