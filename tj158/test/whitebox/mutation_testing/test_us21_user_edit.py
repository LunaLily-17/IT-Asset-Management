from tj158.test.account_edit import Edit


class MutationOracles(Edit):
    def test_self_exclusion(self):
        """#21 An account can keep its own username and email when edited; a bug here would reject this edit."""
        self.assertEqual(self.edit(username="Alex").username, "Alex")

    def test_other_fields_preserved(self):
        before = self.target
        updated = self.edit(full_name="Alex M")
        self.assertEqual(updated.password_hash, before.password_hash)
        self.assertEqual(updated.employee_id, before.employee_id)
