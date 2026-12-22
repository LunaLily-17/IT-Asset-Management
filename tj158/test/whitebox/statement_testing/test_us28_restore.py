from tj158.test.account_flows import CREATE, Flow, new_user_answers
from tj158.test.accounts import NEW_USER
from tj158.test.restore import Restore


class Statements(Restore, Flow):
    def test_st_001_restore_through_menu(self):
        text = self.admin("5", "1", *CREATE, *new_user_answers(NEW_USER), "0", "5", "3", "1", "RESTORE")
        self.assertIn("Restored BKP-", text)
        self.assertIn("Safety backup: BKP-", text)
        self.assertNotIn("sam", self.usernames())

    def test_st_002_no_backups(self):
        text = self.admin("5", "3")
        self.assertIn("(no records)", text)
