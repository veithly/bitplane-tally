import itertools
import random
import unittest

from bitplane_tally import Tally


class TallyTest(unittest.TestCase):
    def check_rows(self, width, rows):
        t = Tally(width)
        counts = [0] * width
        for mask, weight in rows:
            t.add(mask, weight)
            for i in range(width):
                if mask >> i & 1:
                    counts[i] += weight
        self.assertEqual(t.width, width)
        self.assertEqual([t[i] for i in range(width)], counts)
        for fn, query in [(min, t.minimum), (max, t.maximum)]:
            value = fn(counts)
            winners = sum(1 << i for i, v in enumerate(counts) if v == value)
            self.assertEqual(query(), (value, winners))
        for threshold in {0, 1, max(counts) + 1, *counts}:
            expected = sum(1 << i for i, v in enumerate(counts) if v >= threshold)
            self.assertEqual(t.at_least(threshold), expected)

    def test_empty_and_zero_weight(self):
        self.check_rows(1, [])
        self.check_rows(8, [(255, 0), (0, 500)])

    def test_exhaustive_small(self):
        choices = list(itertools.product(range(8), (0, 1, 2, 5)))
        for rows in itertools.product(choices, repeat=2):
            self.check_rows(3, rows)

    def test_seeded_reference(self):
        rng = random.Random(4271)
        for _ in range(150):
            width = rng.randrange(1, 130)
            self.check_rows(width, [(rng.getrandbits(width), rng.getrandbits(16))
                                    for _ in range(rng.randrange(1, 40))])

    def test_carries(self):
        self.check_rows(4, [(15, (1 << 257) - 1), (3, 1), (6, 1 << 258),
                            (12, (1 << 260) - 1), (10, 3)])

    def test_repeated_stream(self):
        t = Tally(128)
        for j in range(1, 258):
            t.add(17)
            self.assertEqual(t.maximum(), (j, 17))
            self.assertEqual(t.at_least(j + 1), 0)
            self.assertEqual(t.at_least(j), 17)

    def test_wide_and_sparse(self):
        t = Tally(100_003)
        high = 1 << (t.width - 1)
        t.add(high | 1, 3)
        t.add(1, 7)
        self.assertEqual(t.maximum(), (10, 1))
        self.assertEqual(t.at_least(3), high | 1)
        self.assertEqual(t.at_least(4), 1)
        self.assertEqual(t.minimum(), (0, high - 2))

    def test_input_validation_is_atomic(self):
        for width in (0, -1, None, False, 2.0, "5"):
            with self.assertRaises((TypeError, ValueError)):
                Tally(width)
        t = Tally(4)
        t.add(3)
        for mask, weight in ((-1, 2), (16, 0), (3, True), (True, 4),
                             (3, -1), (3.0, 1), (5, 2.0), (None, 1)):
            with self.assertRaises((TypeError, ValueError)):
                t.add(mask, weight)
            self.assertEqual(t.maximum(), (1, 3))
        for bad in (-1, 4, True, None):
            with self.assertRaises((TypeError, IndexError)):
                _ = t[bad]
        for bad in (-1, 4.5, False):
            with self.assertRaises((TypeError, ValueError)):
                t.at_least(bad)


if __name__ == "__main__":
    unittest.main()
