from tj158.test.account_edit import Edit


class Partitions(Edit):
    def test_valid_changes(self):
        """#21 Valid edits are saved and trimmed."""
        changed = self.edit(username=" alex.m ", full_name=" Alex M ", email=" alexm@example.com ")
        self.assertEqual((changed.username, changed.full_name, changed.email),
                         ("alex.m", "Alex M", "alexm@example.com"))

    def test_invalid_values(self):
        for values in (
            ("", "Alex Morgan", "alex@example.com", "Employee"),
            ("alex", "Alex Morgan", "not-an-email", "Employee"),
            ("alex", "Alex Morgan", "alex@example.com", "Manager"),
        ):
            self.reject_edit(ValueError, self.target.user_id, *values)

    def test_conflicts_with_other_accounts(self):
        self.reject_edit(ValueError, self.target.user_id, "win", "Alex Morgan", "alex@example.com", "Employee")
        self.reject_edit(ValueError, self.target.user_id, "alex", "Alex Morgan", "win@example.com", "Employee")

    def test_unknown_account(self):
        self.reject_edit(LookupError, 404, "alex", "Alex Morgan", "alex@example.com", "Employee")

    def test_case_change_of_own_username(self):
        self.assertEqual(self.edit(username="ALEX").username, "ALEX")
