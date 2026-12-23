from itertools import product

from tj158.test.accounts import PASSWORD
from tj158.test.authentication import Authentication


class Conditions(Authentication):
    def test_exists_active_password_conditions(self):
        """#25 Conditions: user exists, account active, password correct."""
        for exists, active, correct in product((True, False), (True, False), (True, False)):
            user = self.user("alex")
            user.active = active
            self.repository.update(user)
            result = self.result("alex" if exists else "ghost", PASSWORD if correct else "Wrong1234")
            self.assertEqual(result, "ok" if (exists and active and correct) else "rejected",
                             (exists, active, correct))
