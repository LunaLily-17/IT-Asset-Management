from services import system_admin_service as admin
from tj158.test.restore import Restore


class MutationOracles(Restore):
    def test_safety_backup_taken_before_replace(self):
        backup_id = self.make_backup()["backup_id"]
        self.create()
        result = self.restore(backup_id)
        self.assertEqual(len(admin.list_backups()), 2)
        self.assertIn("sam", [u["username"] for u in self.read_backup(result["safety_backup_id"])["users"]])

    def test_invalid_backup_takes_no_safety_copy(self):
        backup_id = self.make_backup()["backup_id"]
        self.write_backup(backup_id, "broken")
        with self.assertRaises(admin.BackupInvalid):
            self.restore(backup_id)
        self.assertEqual(len(self.backup_files()), 1)
