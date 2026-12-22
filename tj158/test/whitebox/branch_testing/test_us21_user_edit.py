from tj158.test.account_edit import Edit
from tj158.test.account_flows import EDIT, Flow


class Branches(Edit, Flow):
    def test_br_001_require_missing(self):
        self.reject_edit(LookupError, "abc", "x", "Xx", "x@example.com", "Employee")

    def test_br_002_unique_check_skips_self(self):
        self.assertEqual(self.edit(full_name="Alexandra Morgan").full_name, "Alexandra Morgan")

    def test_br_003_menu_unknown_id_and_duplicate(self):
        text = self.admin(*EDIT, "42", *EDIT, "4", "win", "", "", "")
        self.assertIn("No user account has ID 42.", text)
        self.assertIn("username is already in use", text)
        self.assertEqual(self.user("alex").username, "alex")

    def test_br_004_menu_invalid_email(self):
        text = self.admin(*EDIT, "4", "", "", "alex-at-example", "")
        self.assertIn("Error:", text)
