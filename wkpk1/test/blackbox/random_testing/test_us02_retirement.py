from random import Random
from unittest import TestCase

from wkpk1.test.retirement import request


class Reasons(TestCase):
    def test_random_lengths(self):
        # Sample both invalid tails around the inclusive 1–500 range with a repeatable seed.
        rng = Random(3)
        for _ in range(100):
            size = rng.randrange(650)
            if 1 <= size <= 500:
                self.assertEqual(request(reason="x" * size).reason, "x" * size)
            else:
                with self.assertRaises(ValueError):
                    request(reason="x" * size)
