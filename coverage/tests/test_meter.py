import random
import unittest
from candidate import covered


class Meter(unittest.TestCase):
    def test_clip(self):
        self.assertEqual(covered([(-5, 2), (8, 13)], 0, 10), 4)

    def test_empty(self):
        for start, stop in [(1, 0), (2, 2), (0, 9)]:
            self.assertEqual(covered([(9, 2), (1, 1)], start, stop), 0)
        self.assertEqual(covered([(0, 10)], 6, 3), 0)

    def test_nested(self):
        self.assertEqual(covered([(1, 10), (2, 3), (5, 12)], 0, 20), 11)

    def test_generator(self):
        self.assertEqual(covered(iter([(8, 11), (2, 9), (2, 9)]), 4, 10), 6)

    def test_preserves_input(self):
        data = [[4, 6], [1, 4]]
        self.assertEqual(covered(data, 1, 7), 5)
        self.assertEqual(data, [[4, 6], [1, 4]])

    def test_sparse(self):
        n = 10**12
        self.assertEqual(covered([(-n, 0), (n-2, n)], -n, n), n+2)

    def test_independent_oracle(self):
        rng = random.Random(401)
        for _ in range(150):
            spans = [(rng.randrange(-10, 11), rng.randrange(-10, 11))
                     for _ in range(rng.randrange(12))]
            count = sum(any(a <= t < b for a, b in spans) for t in range(-4, 8))
            self.assertEqual(covered(spans, -4, 8), count, spans)
