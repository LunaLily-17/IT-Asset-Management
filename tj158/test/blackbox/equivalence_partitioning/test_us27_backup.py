import json
from unittest.mock import patch

from database import db_json
from services import system_admin_service as admin
from tj158.test.backup import Backup


class Partitions(Backup):
    def test_backup_contains_database_and_users(self):
        """#27 The backup holds every collection and every user, with a matching checksum."""
        summary = self.make_backup()
        document = self.read_backup(summary["backup_id"])
        self.assertEqual(set(document["db"]), set(db_json.COLLECTIONS))
        self.assertEqual(len(document["users"]), 5)
        self.assertEqual(document["format_version"], 1)
        admin.validate_backup(document)

    def test_repeated_backups_do_not_overwrite(self):
        ids = {self.make_backup()["backup_id"] for _ in range(3)}
        self.assertEqual(len(ids), 3)
        self.assertEqual(len(self.backup_files()), 3)

    def test_list_without_folder_or_with_damaged_files(self):
        self.assertEqual(admin.list_backups(), [])
        good = self.make_backup()["backup_id"]
        self.write_backup("BKP-20260101T000000Z-AAAAAA", "{broken")
        self.write_backup("BKP-20260101T000000Z-BBBBBB", {"backup_id": "x"})
        self.assertEqual([b["backup_id"] for b in admin.list_backups()], [good])

    def test_failed_backup_is_reported(self):
        with patch("pathlib.Path.replace", side_effect=OSError("disk full")), self.assertRaises(OSError):
            self.make_backup()
        # The failed write leaves no finished backup, so nothing can be listed or restored.
        self.assertEqual(admin.list_backups(), [])
        self.assertEqual(self.backup_files(), [])
