from random import Random
from unittest import TestCase

from pydantic import ValidationError

from models.system_admin_schema import UserUpdate

VALUES = dict(username="alex", full_name="Alex Morgan", email="alex@example.com", role="Employee")


class Lengths(TestCase):
    def test_random_lengths(self):
        rng = Random(21)
        for _ in range(100):
            size = rng.randrange(70)
            if 3 <= size <= 50:
                self.assertEqual(len(UserUpdate(**dict(VALUES, username="u" * size)).username), size)
            else:
                with self.assertRaises(ValidationError):
                    UserUpdate(**dict(VALUES, username="u" * size))
