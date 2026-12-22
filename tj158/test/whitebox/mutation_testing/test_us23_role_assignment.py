from tj158.test.roles import Roles


class MutationOracles(Roles):
    def test_previous_role_recorded(self):
        self.assign("alex", "Auditor")
        details = self.events("USER_ROLE_ASSIGNED")[0][2]
        self.assertEqual(details["previous_role"], "Employee")
        self.assertEqual(details["new_role"], "Auditor")

    def test_inactive_guard(self):
        self.users.deactivate_user(4)
        with self.unchanged(ValueError):
            self.assign("alex", "Auditor")
        self.assertEqual(self.user("alex").role, "Employee")
