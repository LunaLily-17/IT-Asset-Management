import pytest

from services import system_admin_service as admin
from tj158.test.restore import Restore


@pytest.mark.parametrize("backup_id", [
    "", "BKP-2026", "../users", "BKP-20261201T090000Z-ABCDEF0", "bkp-20261201t090000z-abcdef",
    "BKP-20261201T090000Z-abcdef", None,
])
def test_malformed_backup_ids_are_not_found(users, seeded, backup_id):
    with pytest.raises(admin.NotFound):
        admin.restore_backup(backup_id, users.repository, performed_by="1")
    assert len(users.list_users()) == 5


class Limits(Restore):
    def test_well_formed_but_missing_id(self):
        with self.assertRaises(admin.NotFound):
            self.restore("BKP-20261201T090000Z-ABCDEF")
        self.assertFalse(self.backup_dir.exists() and self.backup_files())
