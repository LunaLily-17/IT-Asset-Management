from database import db_json
from services import system_admin_service as admin
from tj158.test.restore import Restore


class Partitions(Restore):
    def test_valid_backup_restores_database_and_users(self):
        """#28 A valid backup brings back the database and the users, with a safety backup."""
        backup = self.make_backup()
        self.create()
        db_json.DB["hardware_assets"]["HW-1"] = {"asset_id": "HW-1"}
        db_json.save_db()
        result = self.restore(backup["backup_id"])
        self.assertEqual(self.usernames(), ["alex", "franklin", "rohit", "tino", "win"])
        self.assertEqual(db_json.load_db()["hardware_assets"], {})
        self.assertNotEqual(result["safety_backup_id"], backup["backup_id"])
        safety = self.read_backup(result["safety_backup_id"])
        self.assertEqual(len(safety["users"]), 6)
        self.assertIn("SYSTEM_RESTORED", [e["event_type"] for e in db_json.DB["audit_logs"].values()])

    def test_damaged_backups_are_refused(self):
        backup_id = self.make_backup()["backup_id"]
        self.create()
        document = self.read_backup(backup_id)
        document["users"] = []
        self.write_backup(backup_id, document)
        before = self.snapshot()
        with self.assertRaises(admin.BackupInvalid):
            self.restore(backup_id)
        self.assert_unchanged(before)
        self.write_backup(backup_id, "[]")
        with self.assertRaises(admin.BackupInvalid):
            self.restore(backup_id)
        self.assert_unchanged(before)

    def test_older_backup_without_new_collections(self):
        backup_id = self.make_backup()["backup_id"]
        document = self.read_backup(backup_id)
        document["db"].pop("employee_requests")
        document["checksum"] = admin._checksum(document["db"], document["users"])
        self.write_backup(backup_id, document)
        self.restore(backup_id)
        self.assertEqual(db_json.DB["employee_requests"], {})
