from tj158.test.account_flows import Flow
from tj158.test.backup import Backup


class Statements(Backup, Flow):
    def test_st_001_backup_through_menu(self):
        text = self.admin("5", "1", "5", "2")
        self.assertIn("Backup BKP-", text)
        self.assertIn("(5 users, checksum", text)
        self.assertEqual(len(self.backup_files()), 1)
