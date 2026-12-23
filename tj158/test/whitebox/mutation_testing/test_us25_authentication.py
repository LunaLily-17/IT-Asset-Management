from services import auth_service as auth
from tj158.test.accounts import PASSWORD
from tj158.test.authentication import Authentication


class MutationOracles(Authentication):
    def test_generic_error_text(self):
        for username, password in (("ghost", PASSWORD), ("tino", "Wrong1234")):
            try:
                self.login(username, password)
            except auth.AuthenticationError as exc:
                self.assertEqual(str(exc), auth.GENERIC_LOGIN_ERROR)

    def test_success_records_last_login(self):
        self.login("tino", PASSWORD)
        self.assertIsNotNone(self.user("tino").last_login_at)
