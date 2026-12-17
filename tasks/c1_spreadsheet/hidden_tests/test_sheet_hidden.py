import unittest

from sheet import Sheet


class TestHidden(unittest.TestCase):
    def test_avg_ignores_empty(self):
        def scenario():
            s = Sheet()
            s.set('A1', '4')
            s.set('A3', '8')
            s.set('B1', '=AVG(A1:A3)')
            return s.get('B1')
        self.assertEqual(scenario(), 6.0)

    def test_error_propagates(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=1/0')
            s.set('B1', '=A1 + 1')
            return s.get('B1')
        self.assertEqual(scenario(), '#DIV/0!')

    def test_depends_on_cycle(self):
        def scenario():
            s = Sheet()
            s.set('A1', '=A1')
            s.set('B1', '=A1 * 2')
            return s.get('B1')
        self.assertEqual(scenario(), '#CYCLE!')

    def test_recomputed(self):
        def scenario():
            s = Sheet()
            s.set('A1', '1')
            s.set('B1', '=a1*10')
            s.set('A1', '2')
            return s.get('b1')
        self.assertEqual(scenario(), 20)

    def test_reversed_rectangle(self):
        def scenario():
            s = Sheet()
            s.set('A1', '5')
            s.set('B2', '-3')
            s.set('C1', '=min(B2:A1)')
            return s.get('C1')
        self.assertEqual(scenario(), -3)

    def test_failed_set_keeps_content(self):
        def scenario():
            s = Sheet()
            s.set('A1', '7')
            try:
                s.set('A1', '=(1')
            except ValueError:
                pass
            return s.get('A1')
        self.assertEqual(scenario(), 7)

    def test_bad_cell_name(self):
        def scenario():
            Sheet().set('A100', '1')
        with self.assertRaises(ValueError):
            scenario()
