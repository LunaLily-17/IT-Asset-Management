"""Shared helpers for restoring from a backup (#28)."""

from services import system_admin_service as admin
from tj158.test.backup import Backup


class Restore(Backup):
    def restore(self, backup_id, actor="1"):
        return admin.restore_backup(backup_id, self.repository, performed_by=actor)

    def usernames(self):
        return sorted(u.username for u in self.repository.get_all())
