"""Behaviour must equal the original code on many random invoices, plus a structural proxy
for readability. The structural part is a proxy only: the human rating stays the reference."""

import ast
import random
import unittest
from pathlib import Path

from invoice import process

ORIGINAL = '''
def original(data):
    r = {}
    t = 0
    l = []
    if data is not None:
        if 'items' in data:
            for i in data['items']:
                if 'price' in i and 'qty' in i:
                    if i['qty'] > 0:
                        p = i['price'] * i['qty']
                        if 'cat' in i:
                            if i['cat'] == 'food':
                                p2 = p + p * 0.055
                            elif i['cat'] == 'book':
                                p2 = p + p * 0.055
                            else:
                                p2 = p + p * 0.2
                        else:
                            p2 = p + p * 0.2
                        l.append({'name': i.get('name', '?'), 'total': round(p2, 2)})
                        t = t + p2
                    else:
                        raise ValueError('bad qty')
                else:
                    raise ValueError('bad item')
            if 'coupon' in data:
                if data['coupon'] == 'TEN':
                    if t >= 50:
                        t = t - t * 0.1
                elif data['coupon'] == 'FIVE':
                    t = t - 5
                    if t < 0:
                        t = 0
                else:
                    raise ValueError('bad coupon')
            if t > 0 and t < 20:
                t = t + 4.9
            r['lines'] = l
            r['total'] = round(t, 2)
        else:
            raise ValueError('no items')
    else:
        raise ValueError('no data')
    return r
'''
namespace = {}
exec(ORIGINAL, namespace)
original = namespace["original"]


def outcome(function, data):
    try:
        return ("ok", function(data))
    except ValueError as error:
        return ("error", str(error))


def random_invoice(rng):
    if rng.random() < 0.03:
        return None
    if rng.random() < 0.03:
        return {}
    items = []
    for _ in range(rng.randint(0, 4)):
        item = {"price": rng.choice([0.99, 1, 2.5, 10, 19.9, 49, 120]), "qty": rng.choice([1, 1, 2, 3, 0])}
        if rng.random() < 0.6:
            item["cat"] = rng.choice(["food", "book", "toy", "tech"])
        if rng.random() < 0.7:
            item["name"] = rng.choice(["pen", "tea", "novel", "cable"])
        if rng.random() < 0.03:
            item.pop("price")
        items.append(item)
    data = {"items": items}
    if rng.random() < 0.5:
        data["coupon"] = rng.choice(["TEN", "FIVE", "TEN", "FIVE", "BAD"])
    return data


class TestBehaviourUnchanged(unittest.TestCase):
    def test_random_invoices(self):
        rng = random.Random(42)
        for _ in range(3000):
            data = random_invoice(rng)
            self.assertEqual(outcome(process, data), outcome(original, data), msg=repr(data))


class TestStructureProxy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tree = ast.parse(Path("invoice.py").read_text(encoding="utf-8"))
        cls.functions = [n for n in ast.walk(cls.tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]

    def test_split_into_functions(self):
        self.assertGreaterEqual(len(self.functions), 3)

    def test_short_functions(self):
        for f in self.functions:
            self.assertLessEqual(f.end_lineno - f.lineno + 1, 25, msg=f.name)

    def test_docstrings(self):
        for f in self.functions:
            self.assertIsNotNone(ast.get_docstring(f), msg=f.name)

    def test_shallow_nesting(self):
        blocks = (ast.If, ast.For, ast.While, ast.With, ast.Try)

        def depth(node, level=0):
            inner = [depth(child, level + isinstance(child, blocks)) for child in ast.iter_child_nodes(node)]
            return max([level, *inner])

        for f in self.functions:
            self.assertLessEqual(depth(f), 3, msg=f.name)

    def test_tax_rates_written_once(self):
        source = Path("invoice.py").read_text(encoding="utf-8")
        self.assertEqual(source.count("0.055"), 1)
        self.assertLessEqual(source.count("0.2"), 1)
