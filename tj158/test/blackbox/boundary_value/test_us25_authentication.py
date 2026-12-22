from datetime import timedelta

from services import auth_service as auth
from tj158.test.accounts import PASSWORD
from tj158.test.authentication import Authentication


class Limits(Authentication):
    def test_token_expiry_boundary(self):
        """#25 A token is valid just before its expiry and rejected at the expiry second."""
        user, token, ttl = self.login("tino", PASSWORD)
        issued = auth.utc_now()
        token, ttl = auth.create_access_token(user, issued)
        self.assertEqual(ttl, 3600)
        auth.decode_access_token(token, issued + timedelta(seconds=ttl - 1))
        with self.assertRaises(auth.InvalidToken):
            auth.decode_access_token(token, issued + timedelta(seconds=ttl))

    def test_blank_credentials(self):
        for username, password in (("", PASSWORD), ("tino", ""), (None, None)):
            self.assertEqual(self.result(username, password), "rejected")

    def test_username_whitespace_and_case(self):
        self.assertEqual(self.result("  TINO ", PASSWORD), "ok")
