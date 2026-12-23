from inspect import getsource
from unittest import TestCase

from services import asset_lifecycle_service as life


class Mutations(TestCase):
    def test_guard_deletions(self):
        # Each input triggers just one guard, so disabling it changes rejection to acceptance.
        source = getsource(life.check_disposal_allowed)
        cases = {
            "has_active_assignment": ("Available", "Dispose", True, False),
            'status == "Disposed"': ("Disposed", "Dispose", False, False),
            'action == "Retire" and status == "Retired"': ("Retired", "Retire", False, False),
            "has_open_maintenance": ("Available", "Retire", False, True),
        }
        for guard, args in cases.items():
            with self.assertRaises(life.WorkflowConflict):
                life.check_disposal_allowed(*args)
            namespace = {"WorkflowConflict": life.WorkflowConflict}
            exec(source.replace(f"if {guard}:", "if False:"), namespace)
            self.assertIsNone(namespace["check_disposal_allowed"](*args))
