import unittest

from sheet import Sheet


class TestVisible(unittest.TestCase):
    def test_step1_empty_cell(self):
        def scenario():
            return Sheet().get('C9')
        self.assertEqual(scenario(), None)

    def test_step1_int_and_float(self):
        def scenario():
            s = Sheet()
            s.set('A1', ' 12 ')
            s.set('b2', '-2.5')
            return [s.get('a1'), s.get('B2')]
        self.assertEqual(scenario(), [12, -2.5])

    def test_step1_bad_name(self):
        def scenario():
            Sheet().set('A100', '1')
        with self.assertRaises(ValueError):
            scenario()

    def test_step1_not_a_number(self):
        def scenario():
            Sheet().set('A1', '1e3')
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_precedence(self):
        def scenario():
            s = Sheet()
            s.set('B1', '=2 + 3 * 4')
            return s.get('B1')
        self.assertEqual(scenario(), 14)

    def test_step2_unary_and_parentheses(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=-(1 + 2) * 2 / 4')
            return s.get('A1')
        self.assertEqual(scenario(), -1.5)

    def test_step2_syntax_error(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=2 + * 3')
        with self.assertRaises(ValueError):
            scenario()

    def test_step3_reference(self):
        def scenario():
            s = Sheet()
            s.set('A1', '2')
            s.set('B1', '=A1 + 3 * a1')
            return s.get('B1')
        self.assertEqual(scenario(), 8)

    def test_step3_empty_counts_zero(self):
        def scenario():
            s = Sheet()
            s.set('B1', '=C3 - 1')
            return s.get('B1')
        self.assertEqual(scenario(), -1)

    def test_step4_sum_range(self):
        def scenario():
            s = Sheet()
            for k, v in enumerate(['1', '2', '3.5'], 1):
                s.set(f'A{k}', v)
            s.set('B1', '=SUM(A1:A3)')
            return s.get('B1')
        self.assertEqual(scenario(), 6.5)

    def test_step4_avg_ignores_empty(self):
        def scenario():
            s = Sheet()
            s.set('A1', '4')
            s.set('A3', '8')
            s.set('B1', '=avg(A1:A3)')
            return s.get('B1')
        self.assertEqual(scenario(), 6.0)

    def test_step5_division_by_zero(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=1 / (B1 - B1)')
            return s.get('A1')
        self.assertEqual(scenario(), '#DIV/0!')

    def test_step5_error_propagates(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=1/0')
            s.set('B1', '=A1 + 1')
            return s.get('B1')
        self.assertEqual(scenario(), '#DIV/0!')

    def test_step6_cycle(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=B1 + 1')
            s.set('B1', '=A1')
            return [s.get('A1'), s.get('B1')]
        self.assertEqual(scenario(), ['#CYCLE!', '#CYCLE!'])

    def test_step6_self_reference(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=A1 * 2')
            return s.get('A1')
        self.assertEqual(scenario(), '#CYCLE!')
