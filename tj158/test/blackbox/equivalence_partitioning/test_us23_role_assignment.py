from services import system_admin_service as admin
from tj158.test.roles import Roles


class Partitions(Roles):
    def test_valid_role_change(self):
        self.assertEqual(self.assign("alex", " Auditor ").role, "Auditor")

    def test_invalid_roles(self):
        for role in ("", None, "Guest", "auditor"):
            with self.unchanged(ValueError):
                self.assign("alex", role)

    def test_inactive_and_missing(self):
        self.users.deactivate_user(self.user_id("alex"))
        with self.unchanged(ValueError):
            self.assign("alex", "Auditor")
        with self.unchanged(LookupError):
            self.users.assign_role(123, "Auditor")

    def test_permission_partitions(self):
        updated = admin.update_role_permissions("Auditor", ["audit:read", "audit:read", "asset:read"], "1")
        self.assertEqual(updated["permissions"], ["asset:read", "audit:read"])
        with self.assertRaises(ValueError):
            admin.update_role_permissions("Auditor", ["audit:delete"], "1")
        with self.assertRaises(admin.NotFound):
            admin.update_role_permissions("Guest", ["audit:read"], "1")
        with self.assertRaises(admin.NotFound):
            admin.get_role_permissions("Guest")
        self.assertEqual(len(admin.get_all_roles()), 4)
