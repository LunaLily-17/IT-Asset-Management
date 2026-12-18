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


@pytest.fixture
def repo(data_dir):
    repository = UserRepository(data_dir / "users.json")
    repository.add(
        User(
            user_id=1,
            username="tino",
            full_name="Tino",
            email="t@e.com",
            role="System Administrator",
        )
    )
    return repository


def test_list_backups_empty_and_skips_bad_files(repo, data_dir, rec):
    """WB-ADM-05: no folder -> []; bad JSON / bad name files are skipped."""
    empty = admin.list_backups()
    good = admin.create_backup(repo, performed_by="1")
    (data_dir / "backups" / "BKP-20260101T000000Z-AAAAAA.json").write_text("{not json")
    (data_dir / "backups" / "BKP-junk.json").write_text("{}")
    listed = [backup["backup_id"] for backup in admin.list_backups()]
    rec(S + "list_backups", "empty dir, then 1 good + 2 bad files", "[], [good]", (empty, listed))
    assert empty == []
    assert listed == [good["backup_id"]]


@pytest.mark.parametrize("cid,document,message", [
    pytest.param("WB-ADM-06", [], "root", id="WB-ADM-06"),
    pytest.param("WB-ADM-07", {"db": {}, "users": {}}, "data sections", id="WB-ADM-07"),
    pytest.param("WB-ADM-08", {"db": {"x": []}, "users": []}, "Collection x", id="WB-ADM-08"),
    pytest.param("WB-ADM-09", {"db": {"x": {}}, "users": [], "checksum": "0"}, "checksum", id="WB-ADM-09"),
])
def test_validate_backup_branches(rec, cid, document, message):
    with pytest.raises(admin.BackupInvalid) as err:
        admin.validate_backup(document)
    rec(S + "validate_backup", document, f"BackupInvalid({message})", str(err.value))
    assert message in str(err.value)


def test_create_backup_contents_and_audit(repo, data_dir, rec):
    """WB-ADM-13: a backup holds every collection and every user, and is recorded in the audit log."""
    db_json.DB["employees"]["E1"] = {"employee_id": "E1", "name": "Amy"}
    backup = admin.create_backup(repo, performed_by="1")
    document = json.loads((data_dir / "backups" / f"{backup['backup_id']}.json").read_text())
    events = [entry["event_type"] for entry in db_json.DB["audit_logs"].values()]
    got = (
        sorted(document["db"]),
        [user["username"] for user in document["users"]],
        document["created_by"],
        "SYSTEM_BACKUP_CREATED" in events,
    )
    rec(
        S + "create_backup",
        "1 employee, 1 user",
        "all collections + users saved, audit entry written",
        got,
    )
    assert set(db_json.COLLECTIONS) <= set(document["db"])
    assert document["db"]["employees"]["E1"]["name"] == "Amy"
    assert got[1:] == (["tino"], "1", True)
    admin.validate_backup(document)


def test_backup_ids_are_unique_and_path_safe(repo, rec):
    """WB-ADM-14: each backup gets its own ID, and an ID can't point outside the backups folder."""
    ids = {admin.create_backup(repo)["backup_id"] for _ in range(3)}
    refused = []
    for bad_id in ("../itam_db", "BKP-junk", ""):
        try:
            admin._read_backup(bad_id)
            refused.append("read")
        except admin.NotFound:
            refused.append("NotFound")
    rec(
        S + "create_backup / _read_backup",
        "3 backups; IDs '../itam_db', 'BKP-junk', ''",
        "3 different IDs; all bad IDs refused",
        (len(ids), refused),
    )
    assert len(ids) == 3
    assert all(admin.BACKUP_ID_PATTERN.fullmatch(backup_id) for backup_id in ids)
    assert refused == ["NotFound", "NotFound", "NotFound"]


def test_restore_rolls_back_on_save_failure(repo, rec):
    """WB-ADM-10: if saving the restored DB fails, the live DB is put back."""
    db_json.DB["employees"]["E1"] = {"employee_id": "E1"}
    backup = admin.create_backup(repo)
    db_json.DB["employees"]["E2"] = {"employee_id": "E2"}
    real_save = db_json.save_db
    calls = {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] == 2:  # 1: audit entry for the safety backup; 2: saving the restored DB
            raise OSError("disk full")
        real_save()

    with patch.object(db_json, "save_db", side_effect=flaky), pytest.raises(OSError):
        admin.restore_backup(backup["backup_id"], repo)
    got = sorted(db_json.DB["employees"])
    rec(S + "restore_backup (except branch)", "save fails during restore", ["E1", "E2"], got)
    assert got == ["E1", "E2"]


def test_read_backup_invalid_json(repo, data_dir, rec):
    """WB-ADM-11: a well-named but corrupt file -> BackupInvalid."""
    (data_dir / "backups").mkdir(exist_ok=True)
    (data_dir / "backups" / "BKP-20260101T000000Z-ABCDEF.json").write_text("{oops")
    with pytest.raises(admin.BackupInvalid):
        admin.restore_backup("BKP-20260101T000000Z-ABCDEF", repo)
    rec(S + "_read_backup", "corrupt file", "BackupInvalid", "BackupInvalid")


def test_restore_is_all_or_nothing_when_users_write_fails(repo, rec):
    """WB-ADM-12: if writing users.json fails, the database must not stay half-restored."""
    db_json.DB["employees"]["E1"] = {"employee_id": "E1"}
    backup = admin.create_backup(repo)
    db_json.DB["employees"]["E2"] = {"employee_id": "E2"}
    with patch.object(UserRepository, "replace_all", side_effect=boom), pytest.raises(OSError):
        admin.restore_backup(backup["backup_id"], repo)
    on_disk = sorted(json.loads(db_json.DB_FILE_PATH.read_text())["employees"])
    got = (sorted(db_json.DB["employees"]), on_disk)
    rec(
        S + "restore_backup",
        "users.json write fails after DB restored",
        "DB unchanged in memory and on disk: E1,E2",
        got,
    )
    assert got == (["E1", "E2"], ["E1", "E2"])


def test_restore_brings_back_database_and_users(repo, rec):
    """WB-ADM-15: restoring puts back both the database and the user accounts, keeps a safety
    backup of the state before the restore, and records the restore in the audit log.
    """
    db_json.DB["employees"]["E1"] = {"employee_id": "E1"}
    backup = admin.create_backup(repo, performed_by="1")
    db_json.DB["employees"]["E2"] = {"employee_id": "E2"}
    repo.add(User(user_id=2, username="sam", full_name="Sam", email="s@e.com", role="Auditor"))
    result = admin.restore_backup(backup["backup_id"], repo, performed_by="1")
    got = (
        sorted(db_json.DB["employees"]),
        sorted(user.username for user in repo.get_all()),
        result["safety_backup_id"] in [item["backup_id"] for item in admin.list_backups()],
    )
    rec(
        S + "restore_backup",
        "backup with E1 + tino; then add E2 + sam; restore",
        "E1 only, tino only, safety backup kept",
        got,
    )
    assert got == (["E1"], ["tino"], True)
    assert "SYSTEM_RESTORED" in [entry["event_type"] for entry in db_json.DB["audit_logs"].values()]


@pytest.mark.parametrize("cid,damage", [
    pytest.param("WB-ADM-16", "edited", id="WB-ADM-16"),
    pytest.param("WB-ADM-17", "missing", id="WB-ADM-17"),
])
def test_restore_refuses_unreadable_backup_and_changes_nothing(repo, data_dir, rec, cid, damage):
    """WB-ADM-16/17: a backup that was edited (checksum mismatch) or doesn't exist is refused
    before anything is changed, and no safety backup is made.
    """
    db_json.DB["employees"]["E1"] = {"employee_id": "E1"}
    backup = admin.create_backup(repo)
    path = data_dir / "backups" / f"{backup['backup_id']}.json"
    if damage == "edited":
        document = json.loads(path.read_text())
        document["db"]["employees"]["E9"] = {"employee_id": "E9"}
        path.write_text(json.dumps(document))
        backup_id, error = backup["backup_id"], admin.BackupInvalid
    else:
        backup_id, error = "BKP-20260101T000000Z-000000", admin.NotFound
    db_json.DB["employees"]["E2"] = {"employee_id": "E2"}
    backups_before = len(admin.list_backups())
    with pytest.raises(error) as err:
        admin.restore_backup(backup_id, repo)
    got = (type(err.value).__name__, sorted(db_json.DB["employees"]), len(admin.list_backups()))
    rec(
        S + "restore_backup (validation)",
        f"{damage} backup",
        "refused, data unchanged, no safety backup",
        got,
    )
    assert got[1] == ["E1", "E2"]
    assert got[2] == backups_before
