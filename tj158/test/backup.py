"""Shared helpers for database backup (#27) and restore (#28)."""

import json

from services import system_admin_service as admin
from tj158.test.accounts import Accounts


class Backup(Accounts):
    @property
    def backup_dir(self):
        return self.folder / "backups"

    def make_backup(self, actor="1"):
        return admin.create_backup(self.repository, performed_by=actor)

    def backup_files(self):
        if not self.backup_dir.exists():
            return []
        return sorted(self.backup_dir.glob("BKP-*.json"))

    def read_backup(self, backup_id):
        return json.loads((self.backup_dir / f"{backup_id}.json").read_text())

    def write_backup(self, backup_id, document):
        path = self.backup_dir / f"{backup_id}.json"
        path.write_text(document if isinstance(document, str) else json.dumps(document, indent=2))
        return path
