from tj158.test.account_flows import CREATE, Flow, new_user_answers
from tj158.test.accounts import NEW_USER, Accounts


class Loops(Flow):
    def test_l_001_zero_iterations(self):
        """SA20-L-001 #20 loop _ensure_unique • empty store accepts the first account."""
        self.repository.replace_all([])
        self.assertEqual(self.create().user_id, 1)

    def test_l_002_duplicate_at_first_and_last_position(self):
        for username in ("tino", "rohit"):
            with self.assertRaises(ValueError):
                self.create(username=username, email=f"{username}.new@example.com")

    def test_l_003_many_accounts(self):
        for i in range(25):
            self.create(username=f"many{i}", email=f"many{i}@example.com")
        self.assertEqual(len(self.users.list_users()), 30)

    def test_l_004_menu_repeats_after_errors(self):
        bad = new_user_answers(dict(NEW_USER, email="bad"))
        text = self.admin(*CREATE, *bad, *CREATE, *new_user_answers(NEW_USER))
        self.assertIn("Error:", text)
        self.assertIn("Created user 6", text)
