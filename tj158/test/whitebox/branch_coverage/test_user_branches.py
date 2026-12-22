"""BR01–BR10: exception, not-found and rollback branches in the System Administrator code."""
import json
from unittest.mock import patch

import pytest

from database import db_json
from database.user_repository import UserRepository
from models.user import User
from services import audit_service
from services import system_admin_service as admin


def boom(*_a, **_k):
    raise OSError("disk full")


def test_br01_repository_rejects_invalid_json(tmp_path):
    path = tmp_path / "users.json"
    path.write_text("{not json")
    with pytest.raises(ValueError, match="invalid JSON"):
        UserRepository(path).get_all()


def test_br02_repository_rejects_non_list(tmp_path):
    path = tmp_path / "users.json"
    path.write_text("{}")
    with pytest.raises(ValueError, match="JSON list"):
        UserRepository(path).get_all()


def test_br03_repository_update_missing_user(tmp_path):
    repo = UserRepository(tmp_path / "users.json")
    with pytest.raises(LookupError):
        repo.update(User(user_id=9, username="x", full_name="X", email="x@example.com", role="Employee"))


def test_br04_unknown_user_fields_are_ignored():
    user = User.from_dict({"user_id": 1, "username": "a", "full_name": "A", "email": "a@b.c",
                           "role": "Employee", "extra": True})
    assert not hasattr(user, "extra")


def test_br05_permission_update_rolls_back(seeded):
    admin.seed_reference_data()
    before = list(db_json.DB["role_permissions"]["Auditor"])
    with patch.object(db_json, "save_db", side_effect=boom), pytest.raises(OSError):
        admin.update_role_permissions("Auditor", ["audit:read"], "1")
    assert db_json.DB["role_permissions"]["Auditor"] == before


def test_br06_category_create_rolls_back(seeded):
    before = dict(db_json.DB["asset_categories"])
    with patch.object(db_json, "save_db", side_effect=boom), pytest.raises(OSError):
        admin.create_asset_category("Tablet", "TAB", None, "1")
    assert db_json.DB["asset_categories"] == before
    with pytest.raises(admin.Conflict):
        admin.create_asset_category("Laptop two", "lap", None, "1")


def test_br07_category_update_not_found_and_rollback(seeded):
    with pytest.raises(admin.NotFound):
        admin.update_asset_category(99, {"name": "X"}, "1")
    previous = dict(db_json.DB["asset_categories"]["1"])
    with patch.object(db_json, "save_db", side_effect=boom), pytest.raises(OSError):
        admin.update_asset_category(1, {"name": "Notebook", "description": None}, "1")
    assert db_json.DB["asset_categories"]["1"] == previous


def test_br08_audit_write_rolls_back(seeded):
    before = dict(db_json.DB["audit_logs"])
    with patch.object(db_json, "save_db", side_effect=boom), pytest.raises(OSError):
        audit_service.record_event("TEST", "1")
    assert db_json.DB["audit_logs"] == before


def test_br09_restore_rolls_back_when_users_write_fails(users, seeded):
    backup_id = admin.create_backup(users.repository, "1")["backup_id"]
    users.create_user("sam", "Sam", "sam@example.com", "Employee")
    before_db = json.loads(json.dumps(db_json.DB))
    calls = {"n": 0}
    original = UserRepository.replace_all

    def flaky(self, records):
        calls["n"] += 1
        if calls["n"] == 1:
            raise OSError("users write failed")
        return original(self, records)

    with patch.object(UserRepository, "replace_all", flaky), pytest.raises(OSError):
        admin.restore_backup(backup_id, users.repository, "1")
    # The safety backup's audit entry stays, but all data collections are rolled back.
    def without_audit_logs(db):
        return {k: v for k, v in db.items() if k != "audit_logs"}

    strip = without_audit_logs
    assert strip(db_json.DB) == strip(before_db)
    assert len(users.list_users()) == 6
    assert "sam" in [u.username for u in users.list_users()]


def test_br10_read_backup_invalid_json(users, seeded):
    backup_id = admin.create_backup(users.repository, "1")["backup_id"]
    (seeded / "backups" / f"{backup_id}.json").write_text("{oops")
    with pytest.raises(admin.BackupInvalid):
        admin.restore_backup(backup_id, users.repository, "1")
