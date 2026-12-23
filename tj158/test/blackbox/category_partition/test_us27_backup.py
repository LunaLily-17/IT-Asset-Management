from services import system_admin_service as admin
from tj158.test.backup import Backup
from tj158.test.blackbox.category_partition.frames import generated


@generated("backup")
class BackupFrames(Backup):
    def check_frame(self, frame):
        if frame["Users"] == "Extra user":
            self.create()
        first = self.make_backup()
        summaries = [first]
        if frame["Repeat"] == "Twice":
            summaries.append(self.make_backup())
        ids = [s["backup_id"] for s in summaries]
        self.assertEqual(len(set(ids)), len(ids))
        self.assertEqual(len(self.backup_files()), len(ids))
        for summary in summaries:
            self.assertTrue(admin.BACKUP_ID_PATTERN.fullmatch(summary["backup_id"]))
            self.assertEqual(summary["user_count"], 6 if frame["Users"] == "Extra user" else 5)
            self.assertEqual(summary["created_by"], "1")
            admin.validate_backup(self.read_backup(summary["backup_id"]))
        self.assertEqual(len(admin.list_backups()), len(ids))
