from unittest import TestCase

from wkpk1.test.retirement import request


class Limits(TestCase):
    def test_lengths(self):
        # Count characters for text fields but list entries for evidence.
        for field, unit, limit in (("reason", "x", 500), ("notes", "x", 2000),
                                   ("evidence_references", ["x"], 20)):
            for size in (limit - 1, limit):
                self.assertEqual(len(getattr(request(**{field: unit * size}), field)), size)
            with self.assertRaises(ValueError):
                request(**{field: unit * (limit + 1)})
