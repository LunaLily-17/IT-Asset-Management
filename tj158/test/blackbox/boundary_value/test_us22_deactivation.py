from tj158.test.account_flows import DEACTIVATE, Flow
from tj158.test.deactivation import Deactivation


class Limits(Deactivation):
    def test_first_and_last_ids(self):
        """#22 The lowest and highest stored IDs can be deactivated; the next ID is missing."""
        for username in ("tino", "rohit"):
            self.assertFalse(self.deactivate(self.user_id(username)).active)
        with self.assertRaises(LookupError):
            self.deactivate(6)
        self.assertEqual(len(self.users.list_users()), 5)


class MenuLimits(Flow):
    def test_menu_id_limits(self):
        """#22 Terminal user ID prompt rejects 0 and re-prompts, unknown ID reports an error."""
        text = self.admin(*DEACTIVATE, "0", "2", "y", *DEACTIVATE, "99")
        self.assertIn("at least 1", text)
        self.assertIn("win is now inactive", text)
        self.assertIn("No user account has ID 99.", text)
