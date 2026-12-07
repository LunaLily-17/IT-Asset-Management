"""White-box tests for shared System Administrator setup: reference data,
audit writes, db_json and user_repository.
"""
import json
from unittest.mock import patch

import pytest

from database import db_json
from database.user_repository import UserRepository
from models.user import User
from services import audit_service as audit
from services import system_admin_service as admin

S = "services/system_admin_service.py::"
AU = "services/audit_service.py::"


def boom(*_a, **_k):
    raise OSError("disk full")


def test_seed_reference_data_idempotent(data_dir, rec):
    """WB-ADM-01: first call fills (changed=True), second call is a no-op (changed=False)."""
    admin.seed_reference_data()
    with patch.object(db_json, "save_db", side_effect=boom):
        admin.seed_reference_data()  # would raise if it tried to save again
    got = (len(db_json.DB["role_permissions"]), len(db_json.DB["asset_categories"]))
    rec(S + "seed_reference_data", "called twice", (4, 4), got)
    assert got == (4, 4)


def test_role_lookups(data_dir, rec):
    """WB-ADM-02: get_all_roles / get_role_permissions found + not found."""
    admin.seed_reference_data()
    roles = [r["role_id"] for r in admin.get_all_roles()]
    with pytest.raises(admin.NotFound):
        admin.get_role_permissions("Ghost")
    got = admin.get_role_permissions("Auditor")["permissions"]
    rec(S + "get_all_roles / get_role_permissions", "Auditor, Ghost", "4 roles; audit perms; NotFound", (roles, got))
    assert len(roles) == 4 and "audit:read" in got


def test_category_rollbacks_and_not_found(data_dir, rec):
    """WB-ADM-04: create/update rollback on save failure; update unknown id."""
    admin.seed_reference_data()
    with patch.object(db_json, "save_db", side_effect=boom), pytest.raises(OSError):
        admin.create_asset_category("Tablet", "TAB", None)
    with patch.object(db_json, "save_db", side_effect=boom), pytest.raises(OSError):
        admin.update_asset_category(1, {"name": "Changed"})
    with pytest.raises(admin.NotFound):
        admin.update_asset_category(99, {"name": "X"})
    got = (len(db_json.DB["asset_categories"]), db_json.DB["asset_categories"]["1"]["name"])
    rec(S + "create_asset_category / update_asset_category (except branches)", "save_db raises",
        (4, "Laptop"), got)
    assert got == (4, "Laptop")


def test_record_event_rolls_back(data_dir, rec):
    """WB-AUD-01: record_event removes the entry if saving fails."""
    with patch.object(db_json, "save_db", side_effect=boom), pytest.raises(OSError):
        audit.record_event("X", "1")
    rec(AU + "record_event (except branch)", "save_db raises", 0, len(db_json.DB["audit_logs"]))
    assert db_json.DB["audit_logs"] == {}


def test_transaction_rolls_back(data_dir, rec):
    """WB-DB-01: an exception inside transaction() restores the snapshot."""
    with pytest.raises(RuntimeError):
        with db_json.transaction() as db:
            db["employees"]["E1"] = {"employee_id": "E1"}
            raise RuntimeError("stop")
    rec("database/db_json.py::transaction", "raise inside block", "no E1", list(db_json.DB["employees"]))
    assert db_json.DB["employees"] == {}


@pytest.mark.parametrize("cid,content,message", [
    pytest.param("WB-DB-02", "[]", "root", id="WB-DB-02"),
    pytest.param("WB-DB-03", '{"employees": []}', "employees", id="WB-DB-03"),
])
def test_load_db_rejects_bad_files(data_dir, rec, cid, content, message):
    db_json.DB_FILE_PATH.write_text(content)
    with pytest.raises(ValueError) as err:
        db_json.load_db()
    rec("database/db_json.py::load_db", content, f"ValueError({message})", str(err.value))
    assert message in str(err.value)


@pytest.mark.parametrize("cid,content,message", [
    pytest.param("WB-REPO-01", "{bad", "invalid JSON", id="WB-REPO-01"),
    pytest.param("WB-REPO-02", "{}", "JSON list", id="WB-REPO-02"),
])
def test_user_repository_bad_files(tmp_path, rec, cid, content, message):
    path = tmp_path / "users.json"
    path.write_text(content)
    with pytest.raises(ValueError) as err:
        UserRepository(path).get_all()
    rec("database/user_repository.py::UserRepository._load", content, f"ValueError({message})", str(err.value))
    assert message in str(err.value)


def test_user_repository_update_missing_and_unknown_fields(tmp_path, rec):
    """WB-REPO-03: update() of unknown user raises; from_dict ignores unknown keys."""
    repo = UserRepository(tmp_path / "users.json")
    with pytest.raises(LookupError):
        repo.update(User(user_id=5, username="x", full_name="X", email="x@e.com", role="Employee"))
    (tmp_path / "users.json").write_text(json.dumps([{"user_id": 1, "username": "a", "full_name": "A",
                                                      "email": "a@e.com", "role": "Employee", "legacy": 1}]))
    got = repo.get_all()[0].username
    rec("database/user_repository.py::update / models/user.py::User.from_dict", "unknown user; extra key",
        "LookupError; loads 'a'", got)
    assert got == "a"


def test_update_permissions_rolls_back(data_dir, rec):
    """WB-ADM-03: save failure restores previous permissions and drops the audit entry."""
    admin.seed_reference_data()
    before = list(db_json.DB["role_permissions"]["Auditor"])
    with patch.object(db_json, "save_db", side_effect=boom), pytest.raises(OSError):
        admin.update_role_permissions("Auditor", ["audit:read"], performed_by="1")
    got = (db_json.DB["role_permissions"]["Auditor"], len(db_json.DB["audit_logs"]))
    rec(S + "update_role_permissions (except branch)", "save_db raises", (before, 0), got)
    assert got == (before, 0)
