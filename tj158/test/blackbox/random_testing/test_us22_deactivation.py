from random import Random

from tj158.test.accounts import PASSWORD
from tj158.test.deactivation import Deactivation


class RandomDeactivation(Deactivation):
    def test_random_accounts(self):
        """#22 Deactivating random accounts blocks only those accounts."""
        rng = Random(22)
        names = ["tino", "win", "franklin", "alex", "rohit"]
        chosen = set(rng.sample(names, 3))
        for name in chosen:
            self.deactivate(self.user_id(name))
        for name in names:
            self.assertEqual(self.can_login(name, PASSWORD), name not in chosen)
        self.assertEqual(len(self.users.list_users()), 5)
