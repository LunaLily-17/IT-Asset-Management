from random import Random

from services import system_admin_service as admin
from tj158.test.backup import Backup


class RandomBackups(Backup):
    def test_random_changes_are_captured(self):
        rng = Random(27)
        ids = set()
        for i in range(6):
            if rng.random() < 0.5:
                self.create(username=f"rnd{i}", email=f"rnd{i}@example.com")
            summary = self.make_backup()
            ids.add(summary["backup_id"])
            self.assertEqual(summary["user_count"], len(self.users.list_users()))
            admin.validate_backup(self.read_backup(summary["backup_id"]))
        self.assertEqual(len(ids), 6)
