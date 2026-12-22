from random import Random

from services import auth_service as auth
from tj158.test.accounts import PASSWORD
from tj158.test.authentication import Authentication


class RandomPasswords(Authentication):
    def test_random_wrong_passwords(self):
        rng = Random(25)
        alphabet = "abcdefghijkLMNOP12345"
        tried = 0
        for _ in range(25):
            candidate = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 14)))
            if candidate == PASSWORD:
                continue
            self.assertFalse(auth.verify_password(candidate, self.user("tino").password_hash))
            tried += 1
        self.assertGreater(tried, 0)
        self.assertTrue(auth.verify_password(PASSWORD, self.user("tino").password_hash))
