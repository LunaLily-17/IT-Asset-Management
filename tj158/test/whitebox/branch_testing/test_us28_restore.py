from unittest.mock import patch

from database import db_json
from services import system_admin_service as admin
from tj158.test.account_flows import Flow
from tj158.test.restore import Restore


class Branches(Restore, Flow):
    def test_br_001_database_save_failure_rolls_back(self):
        backup_id = self.make_backup()["backup_id"]
        self.create()
        before = self.snapshot()
        real_save = db_json.save_db
        calls = {"n": 0}

        def flaky():
            calls["n"] += 1
            if calls["n"] == 1:
                raise OSError("disk full")
            return real_save()

        with patch.object(db_json, "save_db", side_effect=flaky), self.assertRaises(OSError):
            self.restore(backup_id)
        self.assertEqual(self.snapshot()[0], before[0])
        self.assertIn("sam", self.usernames())

    def test_br_002_menu_confirmation_and_bad_number(self):
        self.make_backup()
        text = self.admin("5", "3", "7", "5", "3", "1", "yes")
        self.assertIn("Choose a number from 1 to 1.", text)
        self.assertIn("Cancelled.", text)

    def test_br_003_collection_not_object_in_backup(self):
        backup_id = self.make_backup()["backup_id"]
        document = self.read_backup(backup_id)
        document["db"]["hardware_assets"] = []
        document["checksum"] = admin._checksum(document["db"], document["users"])
        self.write_backup(backup_id, document)
        with self.assertRaises(admin.BackupInvalid):
            self.restore(backup_id)
