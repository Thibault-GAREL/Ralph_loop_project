import unittest

from sheet import Sheet


class TestHidden(unittest.TestCase):
    def test_step1_emptied(self):
        def scenario():
            s = Sheet()
            s.set('A1', '4')
            s.set('A1', '')
            return s.get('A1')
        self.assertEqual(scenario(), None)

    def test_step1_two_letters(self):
        def scenario():
            Sheet().get('AA1')
        with self.assertRaises(ValueError):
            scenario()

    def test_step2_failed_set_keeps_content(self):
        def scenario():
            s = Sheet()
            s.set('A1', '7')
            try:
                s.set('A1', '=(1')
            except ValueError:
                pass
            return s.get('A1')
        self.assertEqual(scenario(), 7)

    def test_step2_true_division(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=7/2')
            return s.get('A1')
        self.assertEqual(scenario(), 3.5)

    def test_step3_recomputed(self):
        def scenario():
            s = Sheet()
            s.set('A1', '1')
            s.set('B1', '=a1*10')
            s.set('A1', '2')
            return s.get('b1')
        self.assertEqual(scenario(), 20)

    def test_step3_chain(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=B1 + 1')
            s.set('B1', '=C1 * 2')
            s.set('C1', '3')
            return s.get('A1')
        self.assertEqual(scenario(), 7)

    def test_step4_reversed_rectangle(self):
        def scenario():
            s = Sheet()
            s.set('A1', '5')
            s.set('B2', '-3')
            s.set('C1', '=min(B2:A1)')
            return s.get('C1')
        self.assertEqual(scenario(), -3)

    def test_step4_unknown_function(self):
        def scenario():
            Sheet().set('A1', '=FOO(A1)')
        with self.assertRaises(ValueError):
            scenario()

    def test_step5_error_in_range(self):
        def scenario():
            s = Sheet()
            s.set('A2', '=1/0')
            s.set('B1', '=SUM(A1:A3)')
            return s.get('B1')
        self.assertEqual(scenario(), '#DIV/0!')

    def test_step5_negated_error(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=-(2/0)')
            return s.get('A1')
        self.assertEqual(scenario(), '#DIV/0!')

    def test_step6_depends_on_cycle(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=A1')
            s.set('B1', '=A1 * 2')
            return s.get('B1')
        self.assertEqual(scenario(), '#CYCLE!')

    def test_step6_cycle_through_range(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=SUM(A1:B2)')
            return s.get('A1')
        self.assertEqual(scenario(), '#CYCLE!')
