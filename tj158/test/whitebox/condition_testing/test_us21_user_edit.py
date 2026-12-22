from tj158.test.account_edit import Edit


class Conditions(Edit):
    def test_username_and_email_conflicts(self):
        """#21 Conditions: username taken, email taken, both free, own values."""
        cases = [
            ("win", "alex@example.com", False),
            ("alex", "win@example.com", False),
            ("alex.m", "alexm@example.com", True),
            ("alex", "alex@example.com", True),
        ]
        for username, email, ok in cases:
            if ok:
                self.edit(username=username, email=email)
            else:
                self.reject_edit(ValueError, 4, username, "Alex Morgan", email, "Employee")
