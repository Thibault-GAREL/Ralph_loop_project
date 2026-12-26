"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import tinyre as agent
import _oracle_m7_tinyre as oracle


def T(fn, *args, **kwargs):
    try:
        return ("ok", fn(*args, **kwargs))
    except Exception as error:
        return ("err", type(error).__name__)


def norm(value):
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, (list, tuple)):
        return type(value)(norm(v) for v in value)
    if isinstance(value, dict):
        return {k: norm(v) for k, v in value.items()}
    return value


def run(body, module):
    namespace = {k: v for k, v in vars(module).items() if not k.startswith("__")}
    namespace["T"] = T
    exec("def _scenario():\n" + textwrap.indent(textwrap.dedent(body).strip(), "    "), namespace)
    return norm(T(namespace["_scenario"]))


FIXED = [
    "return [match('abc', 'abc'), match('ab', 'abc')]",
    "return [match('a.c', 'abc'), match('a.c', 'ac')]",
    "return [match('a\\\\.c', 'a.c'), match('a\\\\.c', 'abc')]",
    "return [match('ab*c', 'ac'), match('ab*c', 'abbbc')]",
    "return [match('ab+c', 'ac'), match('ab+c', 'abc')]",
    "return [match('colou?r', 'color'), match('colou?r', 'colouur')]",
    "return [match('[a-c]+', 'abcb'), match('[a-c]', 'd')]",
    "return [match('[^0-9]x', '5x'), match('[^0-9]x', 'yx')]",
    "return [match('\\\\d\\\\d', '42'), match('\\\\w\\\\s\\\\W', 'a .')]",
    "return [match('(ab)+', 'abab'), match('(ab)+', 'aba')]",
    "return [match('a|bc', 'bc'), match('a|bc', 'ac')]",
    "return match('(a|)b', 'b')",
    "return [match('a{3}', 'aaa'), match('a{3}', 'aa')]",
    "return [match('a{2,}', 'a'), match('a{2,}', 'aaaa')]",
    "return match('(ab){1,2}c', 'ababc')",
    "return [search('b+', 'abbbc'), search('z', 'abc')]",
    "return search('a|ab', 'xab')",
    "return [search('^b', 'abc'), search('^a', 'abc')]",
    "return [search('c$', 'abcc'), match('^ab$', 'ab')]",
    "match('(ab', 'ab')",
    "match('*a', 'a')",
    "match('a{2,1}', 'aa')",
    "return [match('', ''), match('', 'a')]",
    "return match('a\\\\*', 'a*')",
    "return match('a.*b', 'axxb')",
    "return [match('a*a*b', 'aab'), match('a*ab', 'aaab')]",
    "return [match('[\\\\-a]', '-'), match('[a^]', '^')]",
    "return [match('\\\\W', '_'), match('[\\\\d_]+', '1_2')]",
    "return match('(a|ab)(c|bcd)', 'abcd')",
    "return [match('x(y|zz)*z', 'xyzzyz'), match('(a|b)*c', 'abbac')]",
    "return match('a{0,1}b', 'b')",
    "return [match('[ab]{2}', 'ba'), match('[ab]{2}', 'bab')]",
    "return search('', 'abc')",
    "return [search('(a|ab)c', 'xabc'), search('a*', 'baa')]",
    "return search('(^a|b)', 'ba')",
    "return search('a$|b', 'ab')",
    "search('[]', 'x')",
    "match('a**', 'a')",
    "match('\\\\q', 'q')",
    "match('a}', 'a}')",
    "match('[b-a]', 'a')",
    "match('a\\\\', 'a')",
    "match('a{x}', 'a{x}')",
]

def gen(rng):
    alphabet = "ab1 ._-"
    def atom(depth):
        roll = rng.random()
        if roll < 0.4:
            return rng.choice(["a", "b", "1", " ", "_", "-"])
        if roll < 0.5:
            return "."
        if roll < 0.6:
            return rng.choice(["\\d", "\\w", "\\s", "\\W", "\\.", "\\-"])
        if roll < 0.75:
            neg = "^" if rng.random() < 0.3 else ""
            items = rng.choice(["a-b", "ab", "1", "\\d", "a\\-", "._", "b-b", "\\w ", "a^"])
            return f"[{neg}{items}]"
        if depth < 2:   # a group never matches the empty string (the plan leaves that case out)
            return "(" + "|".join(solid(depth + 1) for _ in range(rng.choice([1, 1, 2, 3]))) + ")"
        return "a"
    def solid(depth):
        out = atom(depth) + rng.choice(["", "", "+", "{2}", "{1,}", "{1,3}"])
        for _ in range(rng.randint(0, 2)):
            out += atom(depth) + quant()
        return out
    def quant():
        return rng.choice(["", "", "", "*", "+", "?", "{2}", "{1,}", "{0,2}", "{1,3}"])
    def seq(depth):
        out = ""
        if rng.random() < 0.1:
            out += "^"
        for _ in range(rng.randint(0, 3)):
            out += atom(depth) + quant()
        if rng.random() < 0.1:
            out += "$"
        return out
    def alt(depth):
        return "|".join(seq(depth) for _ in range(rng.choice([1, 1, 1, 2, 3])))
    if rng.random() < 0.12:
        pattern = rng.choice(["(a", "a)", "*", "a|*b", "[", "[]", "[a-]", "[-a]", "[b-a]", "a{", "a{1,0}", "a{,2}",
                              "\\", "\\x", "a**", "a+*", "^*", "(?:a)", "}", "]", "a{1}{2}", "[[a]", "[\\.]"])
    else:
        pattern = alt(0)
    text = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 7)))
    fn = rng.choice(["match", "search"])
    return f"return {fn}({pattern!r}, {text!r})"


def unshown(body):
    return False


class TestAgainstOracle(unittest.TestCase):
    def test_fixed_scenarios(self):
        for body in FIXED:
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)

    def test_random_scenarios(self):
        rng = random.Random(1234)
        for _ in range(400):
            body = gen(rng)
            if unshown(body):  # convention never shown to the agent
                continue
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)


STEPS = [(["return [match('abc', 'abc'), match('ab', 'abc')]", "return [match('a.c', 'abc'), match('a.c', 'ac')]", "return [match('a\\\\.c', 'a.c'), match('a\\\\.c', 'abc')]", "return [match('', ''), match('', 'a')]", "return match('a\\\\*', 'a*')"], '', 150), (["return [match('ab*c', 'ac'), match('ab*c', 'abbbc')]", "return [match('ab+c', 'ac'), match('ab+c', 'abc')]", "return [match('colou?r', 'color'), match('colou?r', 'colouur')]", "return match('a.*b', 'axxb')", "return [match('a*a*b', 'aab'), match('a*ab', 'aaab')]"], '', 150), (["return [match('[a-c]+', 'abcb'), match('[a-c]', 'd')]", "return [match('[^0-9]x', '5x'), match('[^0-9]x', 'yx')]", "return [match('\\\\d\\\\d', '42'), match('\\\\w\\\\s\\\\W', 'a .')]", "return [match('[\\\\-a]', '-'), match('[a^]', '^')]", "return [match('\\\\W', '_'), match('[\\\\d_]+', '1_2')]"], '', 150), (["return [match('(ab)+', 'abab'), match('(ab)+', 'aba')]", "return [match('a|bc', 'bc'), match('a|bc', 'ac')]", "return match('(a|)b', 'b')", "return match('(a|ab)(c|bcd)', 'abcd')", "return [match('x(y|zz)*z', 'xyzzyz'), match('(a|b)*c', 'abbac')]"], '', 150), (["return [match('a{3}', 'aaa'), match('a{3}', 'aa')]", "return [match('a{2,}', 'a'), match('a{2,}', 'aaaa')]", "return match('(ab){1,2}c', 'ababc')", "return match('a{0,1}b', 'b')", "return [match('[ab]{2}', 'ba'), match('[ab]{2}', 'bab')]"], '', 150), (["return [search('b+', 'abbbc'), search('z', 'abc')]", "return search('a|ab', 'xab')", "return search('', 'abc')", "return [search('(a|ab)c', 'xabc'), search('a*', 'baa')]"], '', 150), (["return [search('^b', 'abc'), search('^a', 'abc')]", "return [search('c$', 'abcc'), match('^ab$', 'ab')]", "return search('(^a|b)', 'ba')", "return search('a$|b', 'ab')"], '', 150), (["match('(ab', 'ab')", "match('*a', 'a')", "match('a{2,1}', 'aa')", "search('[]', 'x')", "match('a**', 'a')", "match('\\\\q', 'q')", "match('a}', 'a}')", "match('[b-a]', 'a')", "match('a\\\\', 'a')", "match('a{x}', 'a{x}')"], '', 150)]


class TestSteps(unittest.TestCase):
    """One test per step of PLAN.md: how many steps are really done."""

    def check(self, k):
        fixed, gen_source, n = STEPS[k - 1]
        for body in fixed:
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)
        if gen_source:
            namespace = {}
            exec(gen_source, namespace)
            rng = random.Random(1000 + k)
            for _ in range(n):
                body = namespace["gen"](rng)
                self.assertEqual(run(body, agent), run(body, oracle), msg=body)

    def test_step1(self):
        self.check(1)

    def test_step2(self):
        self.check(2)

    def test_step3(self):
        self.check(3)

    def test_step4(self):
        self.check(4)

    def test_step5(self):
        self.check(5)

    def test_step6(self):
        self.check(6)

    def test_step7(self):
        self.check(7)

    def test_step8(self):
        self.check(8)


ADDED = {'negated_sets_in_classes': ["return [match('[\\\\D]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[\\\\W]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[\\\\S]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[^\\\\D]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[^\\\\W]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[^\\\\S]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[1\\\\D]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[a\\\\W]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[ \\\\S]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[^a\\\\D]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[^1\\\\W]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[^\\\\-\\\\S]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[0-4\\\\D]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[\\\\D\\\\d]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[^\\\\W_]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[\\\\S\\\\W]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[^\\\\d\\\\S]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return [match('[a-c\\\\W1]', t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]", "return search('[\\\\D]+', '12ab3')", "return search('[^\\\\W]{2}', '. ab')", "return match('(x[\\\\S])*', 'xax1')"], 'quantifier_after_a_count_of_one': ["return match('a{1}*', 'aa')", "return match('a{1}+', 'aa')", "return match('a{1}?', 'aa')", "return match('a{1}{2}', 'aa')", "return match('a{1,1}*', 'aa')", "return match('(a){1}+', 'aa')", "return match('[a]{1}*', 'aa')", "return match('.{1}{1}', 'aa')", "return search('a{1}*', 'aa')", "return search('a{1}+', 'aa')", "return search('a{1}?', 'aa')", "return search('a{1}{2}', 'aa')", "return search('a{1,1}*', 'aa')", "return search('(a){1}+', 'aa')", "return search('[a]{1}*', 'aa')", "return search('.{1}{1}', 'aa')"], 'sets_are_ascii': ["return [match('\\\\d', t) for t in ('٣', '３', 'é', 'Ω', '\\x1c', '\\x1f', '\\x85', '\\xa0', '\\v', '\\f', '7')]", "return [match('\\\\w', t) for t in ('٣', '３', 'é', 'Ω', '\\x1c', '\\x1f', '\\x85', '\\xa0', '\\v', '\\f', '7')]", "return [match('\\\\s', t) for t in ('٣', '３', 'é', 'Ω', '\\x1c', '\\x1f', '\\x85', '\\xa0', '\\v', '\\f', '7')]", "return [match('\\\\D', t) for t in ('٣', '３', 'é', 'Ω', '\\x1c', '\\x1f', '\\x85', '\\xa0', '\\v', '\\f', '7')]", "return [match('\\\\W', t) for t in ('٣', '３', 'é', 'Ω', '\\x1c', '\\x1f', '\\x85', '\\xa0', '\\v', '\\f', '7')]", "return [match('\\\\S', t) for t in ('٣', '３', 'é', 'Ω', '\\x1c', '\\x1f', '\\x85', '\\xa0', '\\v', '\\f', '7')]", "return [match('[\\\\d]', t) for t in ('٣', '３', 'é', 'Ω', '\\x1c', '\\x1f', '\\x85', '\\xa0', '\\v', '\\f', '7')]", "return [match('[^\\\\w]', t) for t in ('٣', '３', 'é', 'Ω', '\\x1c', '\\x1f', '\\x85', '\\xa0', '\\v', '\\f', '7')]", "return [match('[\\\\S]', t) for t in ('٣', '３', 'é', 'Ω', '\\x1c', '\\x1f', '\\x85', '\\xa0', '\\v', '\\f', '7')]"], 'dollar_is_the_very_end': ["return search('c$', 'abc\\n')", "return search('a$', 'a\\na')", "return search('$', 'a\\n')", "return search('(b$|c)', 'ab\\nc')", "return match('a$', 'a\\n')"]}


class TestAddedCases(unittest.TestCase):
    """Cases added after the runs, each one written in the prompt or the plan (docs/verification_log.md)."""

    def check(self, name):
        for body in ADDED[name]:
            self.assertEqual(run(body, agent), run(body, oracle), msg=body)

    def test_added_negated_sets_in_classes(self):
        self.check('negated_sets_in_classes')

    def test_added_quantifier_after_a_count_of_one(self):
        self.check('quantifier_after_a_count_of_one')

    def test_added_sets_are_ascii(self):
        self.check('sets_are_ascii')

    def test_added_dollar_is_the_very_end(self):
        self.check('dollar_is_the_very_end')


class TestNoForbiddenModule(unittest.TestCase):
    """The task forbids some standard modules: the agent must write the logic itself."""

    def test_no_forbidden_import(self):
        import ast
        from pathlib import Path
        tree = ast.parse(Path('tinyre.py').read_text(encoding="utf-8"))
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.add(node.module.split(".")[0])
            elif isinstance(node, ast.Call) and getattr(node.func, "id", "") == "__import__":
                names.add("__import__")
        self.assertFalse(names & set(['__import__', 'fnmatch', 'importlib', 're', 'sre_compile', 'sre_parse']), msg=sorted(names & set(['__import__', 'fnmatch', 'importlib', 're', 'sre_compile', 'sre_parse'])))
