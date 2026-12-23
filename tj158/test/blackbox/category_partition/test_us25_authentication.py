from tj158.test.accounts import PASSWORD
from tj158.test.authentication import Authentication


class Partitions(Authentication):
    def test_valid_active_account(self):
        user, token, ttl = self.login("win", PASSWORD)
        self.assertEqual(user.username, "win")
        self.assertEqual(token.count("."), 1)
        self.assertIsNotNone(self.user("win").last_login_at)

    def test_wrong_password_unknown_and_inactive(self):
        """#25 Every failed login gives the same generic rejection."""
        self.assertEqual(self.result("win", "Wrong1234"), "rejected")
        self.assertEqual(self.result("nobody", PASSWORD), "rejected")
        self.users.deactivate_user(self.user_id("win"))
        self.assertEqual(self.result("win", PASSWORD), "rejected")

    def test_account_without_password(self):
        self.users.create_user("nopass", "No Pass", "nopass@example.com", "Auditor")
        self.assertEqual(self.result("nopass", "anything1"), "rejected")
