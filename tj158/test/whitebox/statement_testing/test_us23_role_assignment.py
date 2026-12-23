from services import system_admin_service as admin
from tj158.test.account_flows import ASSIGN_ROLE, Flow
from tj158.test.roles import Roles


class Statements(Roles, Flow):
    def test_st_001_assign_through_menu(self):
        text = self.admin(*ASSIGN_ROLE, "5", "Asset Manager")
        self.assertIn("Current role: Auditor", text)
        self.assertIn("rohit is now a Asset Manager.", text)
        self.assertEqual(self.user("rohit").role, "Asset Manager")

    def test_st_002_permissions_update(self):
        result = admin.update_role_permissions("Employee", ["asset:view_assigned"], "1")
        self.assertEqual(result["permissions"], ["asset:view_assigned"])
        self.assertEqual(admin.get_role_permissions("Employee")["permissions"], ["asset:view_assigned"])
