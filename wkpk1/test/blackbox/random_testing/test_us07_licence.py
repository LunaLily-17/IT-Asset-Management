from random import Random
from unittest import TestCase

from services.asset_lifecycle_service import evaluate_compliance


class Counts(TestCase):
    def test_seeded_counts(self):
        # Disable expiry and conflict to isolate the capacity comparison.
        rng = Random(8)
        for _ in range(100):
            seats, count = rng.randrange(100), rng.randrange(100)
            expected = "Compliant" if seats >= count else "Non-Compliant"
            self.assertEqual(evaluate_compliance(seats, count, False, False)[0], expected)
