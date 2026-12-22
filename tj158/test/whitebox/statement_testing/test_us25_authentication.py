from services import auth_service as auth
from tj158.test.account_flows import Flow
from tj158.test.accounts import PASSWORD
from tj158.test.authentication import Authentication


class Statements(Authentication, Flow):
    def test_st_001_login_logout(self):
        code, text = self.session("0", "x")
        self.assertEqual(code, 0)
        self.assertIn("Welcome, Tino Joseph. You are logged in as System Administrator.", text)
        self.assertIn("Logged out tino.", text)

    def test_st_002_token_round_trip(self):
        user, token, _ = self.login("tino", PASSWORD)
        resolved = auth.resolve_user_from_token(self.users, token)
        self.assertEqual(resolved["role"], "System Administrator")
        self.assertIsNone(auth.resolve_user_from_token(self.users, token + "x"))
        self.users.deactivate_user(user.user_id)
        self.assertIsNone(auth.resolve_user_from_token(self.users, token))
