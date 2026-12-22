"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import isbn as agent
import _oracle_s1_isbn as oracle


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
    "return is_valid_isbn10('0-306-40615-2')",
    "return is_valid_isbn10('0-8044-2957-x')",
    "return isbn10_to_13('0306406152')",
    "return is_valid_isbn13('978-0-306-40615-8')",
    "return isbn13_to_10('978-0-8044-2957-3')",
    "return is_valid_isbn13('979-10-90636-07-1')",
    "return isbn13_to_10('9791090636071')",
    "return is_valid_isbn10('X306406152')",
    'return is_valid_isbn10(306406152)',
    "return is_valid_isbn10('0.306.40615.2')",
]

def gen(rng):
    def isbn10():
        core = "".join(rng.choice("0123456789") for _ in range(9))
        check = (11 - sum((10 - i) * int(c) for i, c in enumerate(core)) % 11) % 11
        return core + ("X" if check == 10 else str(check))

    def isbn13(prefix):
        core = prefix + "".join(rng.choice("0123456789") for _ in range(9))
        total = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(core))
        return core + str((10 - total % 10) % 10)

    s = rng.choice([isbn10(), isbn10(), isbn13("978"), isbn13("979"), isbn13("977"),
                    "".join(rng.choice("0123456789X") for _ in range(rng.choice([9, 10, 11, 13])))])
    roll = rng.random()
    if roll < 0.25:
        k = rng.randrange(len(s))
        s = s[:k] + rng.choice("0123456789") + s[k + 1:]
    elif roll < 0.35:
        k = rng.randrange(len(s) - 1)
        s = s[:k] + s[k + 1] + s[k] + s[k + 2:]
    if rng.random() < 0.4:
        s = "-".join([s[:1], s[1:4], s[4:9], s[9:]]) if rng.random() < 0.5 else " ".join([s[:3], s[3:]])
    if rng.random() < 0.15:
        s = s.lower()
    if rng.random() < 0.05:
        s = s.replace("-", "_") + rng.choice(["", "\u0663"])
    fn = rng.choice(["normalize", "is_valid_isbn10", "is_valid_isbn13", "isbn10_to_13", "isbn13_to_10"])
    arg = repr(s) if rng.random() > 0.03 else rng.choice(["None", "9780306406157"])
    return f"return {fn}({arg})"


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
