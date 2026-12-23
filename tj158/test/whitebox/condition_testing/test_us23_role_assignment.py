from itertools import product

from tj158.test.roles import Roles


class Conditions(Roles):
    def test_active_and_role_conditions(self):
        """#23 Conditions: account active and role defined, all four combinations."""
        for active, valid in product((True, False), (True, False)):
            self.users.repository.replace_all(
                [u for u in self.repository.get_all()]
            )
            user = self.user("alex")
            user.active = active
            user.role = "Employee"
            self.repository.update(user)
            role = "Auditor" if valid else "Guest"
            if active and valid:
                self.assertEqual(self.assign("alex", role).role, role)
            else:
                with self.unchanged(ValueError):
                    self.assign("alex", role)
