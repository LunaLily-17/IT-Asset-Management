from unittest.mock import patch

from database import db_json
from services import system_admin_service as admin
from tj158.test.account_flows import ASSIGN_ROLE, Flow
from tj158.test.roles import Roles


class Branches(Roles, Flow):
    def test_br_001_inactive_account(self):
        self.users.deactivate_user(4)
        with self.unchanged(ValueError):
            self.assign("alex", "Auditor")

    def test_br_002_permission_save_failure_rolls_back(self):
        before = list(db_json.DB["role_permissions"]["Employee"])
        logs = dict(db_json.DB["audit_logs"])
        with patch.object(db_json, "save_db", side_effect=OSError("disk full")), self.assertRaises(OSError):
            admin.update_role_permissions("Employee", ["asset:read"], "1")
        self.assertEqual(db_json.DB["role_permissions"]["Employee"], before)
        self.assertEqual(db_json.DB["audit_logs"], logs)

    def test_br_003_menu_unknown_permission(self):
        text = self.admin("3", "2", "Employee", "asset:fly")
        self.assertIn("Unknown permissions", text)

    def test_br_004_menu_role_by_number(self):
        text = self.admin(*ASSIGN_ROLE, "4", "3")
        self.assertIn("alex is now a Auditor.", text)
