from itertools import product
from unittest import TestCase

from services.asset_lifecycle_service import WorkflowConflict, check_disposal_allowed


class Conditions(TestCase):
    def test_combinations(self):
        # A retired asset blocks repeat retirement but may still be disposed of.
        for args in product(("Available", "Retired", "Disposed"), ("Retire", "Dispose"),
                            (False, True), (False, True)):
            status, action, assigned, maintenance = args
            if assigned or maintenance or status == "Disposed" or (status, action) == ("Retired", "Retire"):
                with self.assertRaises(WorkflowConflict):
                    check_disposal_allowed(*args)
            else:
                self.assertIsNone(check_disposal_allowed(*args))
