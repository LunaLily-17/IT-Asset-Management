from tj158.test.accounts import PASSWORD
from tj158.test.deactivation import Deactivation


class Partitions(Deactivation):
    def test_active_account(self):
        """#22 Deactivating an active account keeps the record and blocks login."""
        changed = self.deactivate()
        self.assertFalse(changed.active)
        self.assertFalse(self.can_login("alex", PASSWORD))
        self.assertEqual(len(self.users.list_users()), 5)
        self.assertEqual(self.events("USER_DEACTIVATED")[0][2]["target_user_id"], self.key)

    def test_already_inactive_account(self):
        self.deactivate()
        self.assertFalse(self.deactivate().active)
        self.assertEqual(len(self.users.list_users()), 5)

    def test_missing_account(self):
        before = self.snapshot()
        with self.assertRaises(LookupError):
            self.deactivate(42)
        self.assert_unchanged(before)

    def test_other_accounts_unaffected(self):
        self.deactivate()
        self.assertTrue(self.can_login("franklin", PASSWORD))
        self.assertTrue(self.user("franklin").active)
