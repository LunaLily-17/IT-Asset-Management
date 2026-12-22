from tj158.test.account_edit import Edit


class Loops(Edit):
    def test_unique_scan_positions(self):
        """#21 The uniqueness scan skips the edited account wherever it is stored."""
        for username in ("tino", "alex", "rohit"):
            self.target = self.user(username)
            self.assertEqual(self.edit(full_name="Renamed User").full_name, "Renamed User")
        self.target = self.user("alex")
        self.reject_edit(ValueError, 4, "rohit", "Alex Morgan", "alex@example.com", "Employee")
