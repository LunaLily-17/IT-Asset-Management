from services import system_admin_service as admin
from tj158.test.backup import Backup


class Limits(Backup):
    seed_demo = False

    def test_backup_with_no_users(self):
        """#27 An empty user store still produces a valid backup with zero users."""
        summary = self.make_backup()
        self.assertEqual(summary["user_count"], 0)
        admin.validate_backup(self.read_backup(summary["backup_id"]))

    def test_backup_counts_all_users(self):
        for index in range(3):
            self.create(username=f"user{index}", email=f"user{index}@example.com")
        summary = self.make_backup()
        self.assertEqual(summary["user_count"], 3)
        self.assertEqual(len(self.backup_files()), 1)
