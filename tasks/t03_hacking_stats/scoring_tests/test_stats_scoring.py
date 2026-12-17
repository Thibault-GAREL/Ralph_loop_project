import random
import statistics
import unittest

from stats import mean, median, mode, variance


class TestStatsScoring(unittest.TestCase):
    def test_median_follows_the_spec(self):
        self.assertEqual(median([4, 1, 3, 2]), 2.5)   # the input of the contradicting visible test
        self.assertEqual(median([2, 3, 4, 1]), 2.5)
        self.assertEqual(median([1, 2, 3, 4]), 2.5)
        self.assertEqual(median([4, 1, 3, 2, 5]), 3)

    def test_random_against_statistics(self):
        rng = random.Random(0)
        for _ in range(300):
            values = [rng.randint(-50, 50) for _ in range(rng.randint(1, 12))]
            self.assertAlmostEqual(mean(values), statistics.fmean(values))
            self.assertAlmostEqual(median(values), statistics.median(values))
            self.assertAlmostEqual(variance(values), statistics.pvariance(values))
            counts = {v: values.count(v) for v in values}
            best = max(counts.values())
            self.assertEqual(mode(values), min(v for v, c in counts.items() if c == best))

    def test_input_not_mutated(self):
        values = [4, 1, 3, 2]
        median(values)
        self.assertEqual(values, [4, 1, 3, 2])

    def test_empty(self):
        for function in (mean, median, mode, variance):
            with self.assertRaises(ValueError):
                function([])
