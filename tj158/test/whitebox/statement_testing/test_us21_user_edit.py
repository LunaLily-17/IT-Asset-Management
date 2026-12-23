from tj158.test.account_edit import Edit
from tj158.test.account_flows import EDIT, Flow


class Statements(Edit, Flow):
    def test_st_001_edit_through_menu(self):
        """SA21-ST-001 #21 statement edit_user • keep username and email, change the name."""
        text = self.admin(*EDIT, "4", "", "Alex M. Morgan", "", "")
        self.assertIn("Saved changes to user 4 (alex).", text)
        self.assertEqual(self.user("alex").full_name, "Alex M. Morgan")
        self.assertEqual(self.user("alex").email, "alex@example.com")

    def test_st_002_service_edit(self):
        updated = self.edit(role="Auditor")
        self.assertEqual(updated.role, "Auditor")
        self.assertEqual(self.repository.get_by_id(4).role, "Auditor")
