from tj158.test.deactivation import Deactivation


class MutationOracles(Deactivation):
    def test_record_not_deleted(self):
        """#22 If a bug deleted the account instead of deactivating it, this test would catch it."""
        self.deactivate()
        self.assertIsNotNone(self.repository.get_by_id(self.key))
        self.assertFalse(self.repository.get_by_id(self.key).active)

    def test_only_target_changes(self):
        self.deactivate()
        self.assertEqual(sum(not u.active for u in self.users.list_users()), 1)
