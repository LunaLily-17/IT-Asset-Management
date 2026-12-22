from tj158.test.account_flows import DEACTIVATE, Flow
from tj158.test.deactivation import Deactivation


class Branches(Deactivation, Flow):
    def test_br_001_missing_user(self):
        with self.assertRaises(LookupError):
            self.users.deactivate_user(0)

    def test_br_002_menu_default_answer_cancels(self):
        text = self.admin(*DEACTIVATE, "4", "")
        self.assertIn("Cancelled.", text)
        self.assertTrue(self.user("alex").active)

    def test_br_003_menu_invalid_yes_no(self):
        text = self.admin(*DEACTIVATE, "4", "maybe", "y")
        self.assertIn("Please answer y or n.", text)
        self.assertFalse(self.user("alex").active)

    def test_br_004_non_numeric_id(self):
        text = self.admin(*DEACTIVATE, "four", "4", "y")
        self.assertIn("Please enter a whole number.", text)
