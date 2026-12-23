from tj158.test.account_flows import DEACTIVATE, Flow
from tj158.test.accounts import PASSWORD
from tj158.test.deactivation import Deactivation


class Partitions(Deactivation):
    def test_existing_missing_and_invalid_ids(self):
        """#22 Existing IDs deactivate, unknown or non-numeric IDs are not found."""
        self.assertFalse(self.deactivate("4").active)
        for bad in (99, "abc"):
            with self.assertRaises(LookupError):
                self.deactivate(bad)

    def test_history_is_kept(self):
        before = self.user("alex").to_dict()
        self.deactivate()
        after = self.user("alex").to_dict()
        for key in ("user_id", "username", "email", "role", "password_hash", "employee_id"):
            self.assertEqual(before[key], after[key])


class MenuPartitions(Flow):
    def test_confirm_decline_and_self(self):
        text = self.admin(*DEACTIVATE, "4", "n", *DEACTIVATE, "1", *DEACTIVATE, "4", "y")
        self.assertIn("Cancelled.", text)
        self.assertIn("You cannot deactivate your own account.", text)
        self.assertIn("alex is now inactive", text)
        self.assertTrue(self.user("tino").active)
        self.assertFalse(self.user("alex").active)
        _, out = self.session("alex", PASSWORD, login=())
        self.assertIn("Invalid username or password.", out)
