from services import system_admin_service as admin
from tj158.test.backup import Backup


class MutationOracles(Backup):
    def test_checksum_detects_user_change(self):
        document = self.read_backup(self.make_backup()["backup_id"])
        document["users"][0]["role"] = "Employee"
        with self.assertRaises(admin.BackupInvalid):
            admin.validate_backup(document)

    def test_backup_does_not_change_live_data(self):
        before = self.snapshot()
        self.make_backup()
        self.assertEqual(self.snapshot()[0], before[0])
