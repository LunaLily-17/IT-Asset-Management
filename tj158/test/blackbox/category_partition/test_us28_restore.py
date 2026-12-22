from services import system_admin_service as admin
from tj158.test.account_flows import Flow
from tj158.test.blackbox.category_partition.frames import generated
from tj158.test.restore import Restore


@generated("restore")
class RestoreFrames(Restore, Flow):
    def check_frame(self, frame):
        backup = self.make_backup()
        backup_id = backup["backup_id"]
        self.create()
        if frame["Backup"] == "Edited":
            document = self.read_backup(backup_id)
            document["users"] = document["users"][:1]
            self.write_backup(backup_id, document)
        if frame["Backup"] == "Not JSON":
            self.write_backup(backup_id, "{not json")
        confirm = "RESTORE" if frame["Confirm"] == "RESTORE" else "restore"
        text = self.admin("5", "3", "1", confirm)
        if frame["Backup"] == "Valid" and confirm == "RESTORE":
            self.assertIn(f"Restored {backup_id}.", text)
            self.assertEqual(self.usernames(), ["alex", "franklin", "rohit", "tino", "win"])
        else:
            self.assertNotIn("Restored BKP", text)
            self.assertIn("sam", self.usernames())
        if frame["Backup"] == "Edited":
            self.assertIn("checksum does not match", text)
        if frame["Backup"] == "Not JSON":
            # Damaged files are left out of the restore list, so they cannot be chosen.
            self.assertIn("(no records)", text)
