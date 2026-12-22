from random import Random

from services.user_service import VALID_ROLES
from tj158.test.roles import Roles


class RandomRoles(Roles):
    def test_random_role_sequence(self):
        """#23 Random role changes always end with the last assigned role."""
        rng = Random(23)
        roles = sorted(VALID_ROLES) + ["Guest", ""]
        last = "Alex Morgan" and self.user("alex").role
        for _ in range(30):
            role = rng.choice(roles)
            if role in VALID_ROLES:
                self.assign("alex", role)
                last = role
            else:
                with self.unchanged(ValueError):
                    self.assign("alex", role)
            self.assertEqual(self.user("alex").role, last)
