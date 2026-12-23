from database import db_json
from tj158.test.restore import Restore


class Loops(Restore):
    def test_missing_collections_are_filled(self):
        """#28 Every known collection missing from an old backup is restored empty."""
        backup_id = self.make_backup()["backup_id"]
        document = self.read_backup(backup_id)
        from services import system_admin_service as admin

        document["db"] = {}
        document["checksum"] = admin._checksum(document["db"], document["users"])
        self.write_backup(backup_id, document)
        self.restore(backup_id)
        self.assertEqual(set(db_json.DB), set(db_json.COLLECTIONS))
        self.assertTrue(all(value == {} for name, value in db_json.DB.items() if name != "audit_logs"))
