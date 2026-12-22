from services import system_admin_service as admin
from tj158.test.backup import Backup


class Conditions(Backup):
    def test_db_and_users_section_conditions(self):
        """#27/#28 validate_backup needs an object db section and a list users section."""
        good = self.read_backup(self.make_backup()["backup_id"])
        for db_ok, users_ok in ((True, True), (True, False), (False, True), (False, False)):
            document = dict(good)
            document["db"] = good["db"] if db_ok else []
            document["users"] = good["users"] if users_ok else {}
            if db_ok and users_ok:
                admin.validate_backup(document)
            else:
                with self.assertRaises(admin.BackupInvalid):
                    admin.validate_backup(document)
