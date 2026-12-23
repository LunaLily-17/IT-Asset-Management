from tj158.test.account_flows import CREATE, Flow, new_user_answers
from tj158.test.accounts import NEW_USER, Accounts, audit_log_events


class Statements(Flow):
    def test_st_001_menu_round_trip(self):
        """SA20-ST-001 #20 statement AdminMenu.create_user • create an employee and an auditor through the terminal."""
        text = self.admin(*CREATE, *new_user_answers(NEW_USER),
                          *CREATE, *new_user_answers(dict(NEW_USER, username="kim", email="kim@example.com", role="Auditor", employee_id="")))
        self.assertIn("Created user 6 (sam, Employee).", text)
        self.assertIn("Created user 7 (kim, Auditor).", text)
        self.assertEqual(self.user("sam").employee_id, "E003")
        self.assertEqual(audit_log_events().count("USER_CREATED"), 2)

    def test_st_002_rejection_statements(self):
        """SA20-ST-002 #20 statement create_user • duplicate, invalid and weak inputs leave the users file intact."""
        self.create()
        for changes in (dict(username="SAM", email="x@example.com"), dict(email="bad"),
                        dict(username="zed", email="zed@example.com", password="short")):
            before = self.snapshot()
            with self.assertRaises(ValueError):
                self.create(**changes)
            self.assert_unchanged(before)

    def test_st_003_employee_requires_employee_id(self):
        text = self.admin(*CREATE, "sam", "Sam Leaver", "sam@example.com", "Employee", "", "E003", "Secur3pass", "Secur3pass")
        self.assertIn("This field is required", text)
        self.assertIn("Created user 6", text)
