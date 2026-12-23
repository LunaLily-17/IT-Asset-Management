from datetime import timedelta

from tj158.test.accounts import PASSWORD
from tj158.test.lockout import START, Lockout


class Conditions(Lockout):
    def test_locked_until_conditions(self):
        """#26 _is_locked: no lock, lock in the future, lock in the past."""
        self.assertEqual(self.result("alex", PASSWORD, START), "ok")
        user = self.user("alex")
        user.locked_until = (START + timedelta(minutes=5)).isoformat()
        self.repository.update(user)
        self.assertEqual(self.result("alex", PASSWORD, START), "locked")
        self.assertEqual(self.result("alex", PASSWORD, START + timedelta(minutes=6)), "ok")
