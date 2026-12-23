import pytest

from services import auth_service as auth
from tj158.test.accounts import PASSWORD
from tj158.test.authentication import Authentication


class Partitions(Authentication):
    def test_each_role_can_log_in(self):
        for username in ("tino", "win", "franklin", "rohit"):
            user, token, _ = self.login(username, PASSWORD)
            self.assertEqual(auth.decode_access_token(token)["role"], user.role)

    def test_password_is_case_sensitive(self):
        self.assertEqual(self.result("tino", PASSWORD.lower()), "rejected")

    def test_malformed_stored_hash(self):
        user = self.user("tino")
        user.password_hash = "broken"
        self.repository.update(user)
        self.assertEqual(self.result("tino", PASSWORD), "rejected")


@pytest.mark.parametrize("stored", [None, "", "md5$1$00$00", "pbkdf2_sha256$x$00$00", "one-part"])
def test_verify_password_rejects_bad_hashes(stored):
    assert auth.verify_password("anything", stored) is False


def test_hash_uses_random_salt():
    first, second = auth.hash_password("Secur3pass"), auth.hash_password("Secur3pass")
    assert first != second
    assert auth.verify_password("Secur3pass", first)
    assert not auth.verify_password("secur3pass", first)
