from services import system_admin_service as admin
from tj158.test.restore import Restore


class Conditions(Restore):
    def test_id_format_and_existence(self):
        """#28 Restore needs a well-formed backup ID and an existing file."""
        backup_id = self.make_backup()["backup_id"]
        self.assertEqual(self.restore(backup_id)["backup_id"], backup_id)
        for bad in ("bad-id", "BKP-20260101T000000Z-AAAAAA"):
            with self.assertRaises(admin.NotFound):
                self.restore(bad)
