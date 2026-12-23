from unittest.mock import patch

from database.user_repository import UserRepository
from services.user_service import UserService
from tj158.test.account_flows import CREATE, Flow, new_user_answers
from tj158.test.accounts import NEW_USER, Accounts


class Branches(Accounts):
    def test_br_001_service_without_audit_logger(self):
        """SA20-BR-001 #20 branch UserService.__init__ • uses a do-nothing audit logger when none is given."""
        service = UserService(UserRepository(self.folder / "other.json"))
        self.assertIsNone(service.audit("USER_CREATED", None))
        self.assertEqual(service.create_user("solo", "Solo User", "solo@example.com", "Auditor").user_id, 1)

    def test_br_002_password_none_skips_hashing(self):
        record = self.create(password=None)
        self.assertIsNone(record.password_hash)

    def test_br_003_blank_employee_id_becomes_none(self):
        # Only an empty employee ID becomes None; spaces are stored trimmed to empty.
        self.assertIsNone(self.create(employee_id="").employee_id)
        self.assertEqual(self.create(username="kim", email="kim@example.com", employee_id="   ").employee_id, "")

    def test_br_004_next_id_after_gap(self):
        users = self.repository.get_all()
        self.repository.replace_all([u for u in users if u.user_id != 5])
        self.assertEqual(self.create().user_id, 5)

    def test_br_005_users_write_failure(self):
        with patch.object(UserRepository, "_save", side_effect=OSError("disk full")), self.assertRaises(OSError):
            self.create()
        self.assertIsNone(self.user("sam"))


class MenuBranches(Flow):
    def test_br_006_cancel_and_invalid_choice(self):
        """SA20-BR-006 #20 branch run_menu • invalid choice re-prompts, b cancels the create action."""
        text = self.admin("1", "99", "4", "sam", "b")
        self.assertIn("Please enter a number from 0 to 8", text)
        self.assertIn("Cancelled.", text)
        self.assertIsNone(self.user("sam"))

    def test_br_007_password_mismatch_then_match(self):
        answers = new_user_answers(NEW_USER)[:-1] + ["Different1", "Secur3pass", "Secur3pass"]
        text = self.admin(*CREATE, *answers)
        self.assertIn("The passwords do not match", text)
        self.assertIn("Created user 6", text)

    def test_br_008_other_roles_do_not_see_admin_menu(self):
        _, text = self.session("0", login=("win", "Passw0rd!23"))
        self.assertNotIn("System Administrator - ", text)
