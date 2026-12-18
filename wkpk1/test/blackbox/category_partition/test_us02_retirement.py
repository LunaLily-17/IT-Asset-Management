from unittest import TestCase

from wkpk1.test.retirement import DISPOSAL, request


class Policy(TestCase):
    def test_disposal_fields(self):
        for missing in DISPOSAL:
            fields = DISPOSAL.copy()
            del fields[missing]
            with self.assertRaisesRegex(ValueError, missing.split("_")[0]):
                request("Dispose", **fields)
        self.assertEqual(request("Dispose", **DISPOSAL).approval_reference, "A1")
        self.assertIsNone(request().approval_reference)
