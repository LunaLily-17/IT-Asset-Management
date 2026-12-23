from itertools import product
from unittest import TestCase

from wkpk1.test.lifecycle import PERMITTED, STATES, life


class ManualMatrix(TestCase):
    def test_all_status_pairs(self):
        # Include reverse and self-transitions to catch extra allowed edges.
        for source, target in product(STATES, repeat=2):
            with self.subTest(source=source, target=target):
                self.assertEqual(life.is_transition_allowed(source, target), (source, target) in PERMITTED)
