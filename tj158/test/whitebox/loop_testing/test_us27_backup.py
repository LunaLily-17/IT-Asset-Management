from services import system_admin_service as admin
from tj158.test.backup import Backup


class Loops(Backup):
    def test_list_zero_one_many(self):
        self.assertEqual(admin.list_backups(), [])
        self.make_backup()
        self.assertEqual(len(admin.list_backups()), 1)
        for _ in range(4):
            self.make_backup()
        listed = admin.list_backups()
        self.assertEqual(len(listed), 5)
        self.assertEqual([b["backup_id"] for b in listed], sorted(b["backup_id"] for b in listed))
