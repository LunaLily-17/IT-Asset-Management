from tj158.test.accounts import PASSWORD
from tj158.test.deactivation import Deactivation


class Conditions(Deactivation):
    def test_active_and_password_conditions(self):
        """#22 Login depends on the account being active and the password matching."""
        self.assertTrue(self.can_login("alex", PASSWORD))
        self.assertFalse(self.can_login("alex", "nope12345"))
        self.deactivate()
        self.assertFalse(self.can_login("alex", PASSWORD))
        self.assertFalse(self.can_login("alex", "nope12345"))
