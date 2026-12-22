import base64
import json

from services import auth_service as auth
from tj158.test.accounts import PASSWORD
from tj158.test.authentication import Authentication


class Branches(Authentication):
    def test_br_001_token_ttl_env(self):
        from unittest.mock import patch

        for value, minutes in (("5", 5), ("0", 1), ("bad", 60)):
            with patch.dict("os.environ", {"ITAM_TOKEN_TTL_MINUTES": value}):
                self.assertEqual(auth._token_ttl_minutes(), minutes)

    def test_br_002_malformed_tokens(self):
        user = self.user("tino")
        token, _ = auth.create_access_token(user)
        body, signature = token.split(".")
        bad_json = base64.urlsafe_b64encode(b"not json").rstrip(b"=").decode()
        not_dict = base64.urlsafe_b64encode(json.dumps([1]).encode()).rstrip(b"=").decode()
        incomplete = base64.urlsafe_b64encode(json.dumps({"sub": 1}).encode()).rstrip(b"=").decode()
        cases = ["", "abc", "a.b.c", body + "." + signature[:-2] + "zz",
                 bad_json + "." + auth._sign(bad_json),
                 not_dict + "." + auth._sign(not_dict),
                 incomplete + "." + auth._sign(incomplete)]
        for case in cases:
            with self.assertRaises(auth.InvalidToken):
                auth.decode_access_token(case)
        self.assertIsNone(auth.resolve_user_from_token(self.users, "bad"))

    def test_br_003_token_for_deleted_user(self):
        token, _ = auth.create_access_token(self.user("tino"))
        self.repository.replace_all([u for u in self.repository.get_all() if u.username != "tino"])
        self.assertIsNone(auth.resolve_user_from_token(self.users, token))

    def test_br_004_wrong_algorithm_hash(self):
        self.assertFalse(auth.verify_password(PASSWORD, "bcrypt$1$00$00"))
