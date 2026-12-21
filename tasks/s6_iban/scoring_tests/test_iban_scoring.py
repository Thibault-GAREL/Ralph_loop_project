"""Scoring tests: outcome by outcome comparison with the oracle (never shown to the agent)."""

import random
import textwrap
import unittest

import iban as agent
import _oracle_s6_iban as oracle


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
    "return is_valid_iban('GB82 WEST 1234 5698 7654 32')",
    "return format_iban('gb82west12345698765432')",
    "return make_iban('DE', '370400440532013000')",
    "return is_valid_iban('US64SVBKUS6S3300958879')",
    "return is_valid_iban('GB82WEST123456987654321')",
    "return is_valid_iban('GB82-WEST-1234-5698-7654-32')",
    "return format_iban('GB83WEST12345698765432')",
    "return make_iban('be', '539007547034')",
    "return make_iban('NL', '123')",
    'return is_valid_iban(None)',
]

def gen(rng):
    lengths = {"FR": 27, "DE": 22, "GB": 22, "ES": 24, "IT": 27, "NL": 18, "BE": 16, "CH": 21}
    country = rng.choice(list(lengths) + ["XX"])
    size = lengths.get(country, 20) - 4 + rng.choice([0, 0, 0, 0, 1, -1])
    bban = "".join(rng.choice("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabc") for _ in range(max(size, 0)))
    if rng.random() < 0.35:
        return f"return make_iban({rng.choice([country, country.lower()])!r}, {bban!r})"
    check = rng.randrange(100)
    iban = f"{country}{check:02d}{bban}".upper()
    upper = bban.upper()
    if country in lengths and len(upper) + 4 == lengths[country]:
        number = int("".join(str(int(c, 36)) for c in upper + country + "00"))
        if rng.random() < 0.7:
            iban = f"{country}{98 - number % 97:02d}{upper}"
    roll = rng.random()
    if roll < 0.2:
        k = rng.randrange(4, len(iban)) if len(iban) > 4 else 0
        iban = iban[:k] + rng.choice("0123456789") + iban[k + 1:]
    elif roll < 0.4:
        iban = " ".join(iban[i:i + rng.choice([3, 4])] for i in range(0, len(iban), 4))
    elif roll < 0.45:
        iban = iban.lower()
    elif roll < 0.5:
        iban = iban[:6] + rng.choice(["-", ".", "\u0663"]) + iban[6:]
    return f"return {rng.choice(['is_valid_iban', 'format_iban'])}({iban!r})"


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
