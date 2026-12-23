from services import system_admin_service as admin
from tj158.test.backup import Backup


class Branches(Backup):
    def test_br_001_backup_without_actor(self):
        summary = admin.create_backup(self.repository)
        self.assertIsNone(summary["created_by"])

    def test_br_002_read_backup_bad_id_and_missing(self):
        for bad in ("../x", "BKP-1"):
            with self.assertRaises(admin.NotFound):
                admin._read_backup(bad)
        with self.assertRaises(admin.NotFound):
            admin._read_backup("BKP-20260101T000000Z-AAAAAA")

    def test_br_003_validate_branches(self):
        good = self.read_backup(self.make_backup()["backup_id"])
        for document, message in (
            ([], "root"),
            ({"db": [], "users": []}, "missing"),
            ({"db": {"x": []}, "users": []}, "must be an object"),
            (dict(good, checksum="0"), "checksum"),
        ):
            with self.assertRaisesRegex(admin.BackupInvalid, message):
                admin.validate_backup(document)

    def test_br_004_list_skips_missing_keys(self):
        self.backup_dir.mkdir(exist_ok=True)
        self.write_backup("BKP-20260101T000000Z-CCCCCC", {"db": {}, "users": []})
        self.assertEqual(admin.list_backups(), [])
