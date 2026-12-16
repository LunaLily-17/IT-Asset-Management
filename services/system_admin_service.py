"""System Administrator: role permissions, reference data, backup and restore.

This shared setup adds exceptions, default roles/categories, and reference-data
helpers. Backup (#27) and restore (#28) are at the end of this file.
"""
import hashlib
import json
import re
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from database import db_json
from services import audit_service

DEFAULT_ROLE_PERMISSIONS = {
    "Asset Manager": [
        "asset:create", "asset:read", "asset:update", "asset:assign",
        "asset:return", "asset:retire", "asset:maintain", "licence:assess",
    ],
    "Employee": [
        "asset:view_assigned", "asset:acknowledge", "asset:return_information",
        "request:create", "report:create",
    ],
    "Auditor": [
        "audit:read", "audit:review", "audit:report", "audit:export",
    ],
    "System Administrator": [
        "user:manage", "role:manage", "permission:manage",
        "reference_data:manage", "system:backup", "system:restore",
    ],
}

DEFAULT_ASSET_CATEGORIES = [
    ("Laptop", "LAP", "Portable computing devices"),
    ("Desktop", "DES", "Desktop computers"),
    ("Monitor", "MON", "Computer display devices"),
    ("Printer", "PRI", "Printing equipment"),
]

ASSET_STATUSES = ["Available", "Assigned", "Under Maintenance", "Retired", "Disposed"]

BACKUP_ID_PATTERN = re.compile(r"^BKP-\d{8}T\d{6}Z-[0-9A-F]{6}$")


class NotFound(Exception):
    pass


class Conflict(Exception):
    pass


class BackupInvalid(Exception):
    pass


def seed_reference_data() -> None:
    """Fill in roles and categories the first time the app runs (idempotent)."""
    with db_json.DB_LOCK:
        changed = False
        if not db_json.DB["role_permissions"]:
            db_json.DB["role_permissions"].update(deepcopy(DEFAULT_ROLE_PERMISSIONS))
            changed = True
        if not db_json.DB["asset_categories"]:
            for index, (name, code, description) in enumerate(DEFAULT_ASSET_CATEGORIES, start=1):
                db_json.DB["asset_categories"][str(index)] = {
                    "category_id": index, "name": name, "code": code,
                    "description": description, "is_active": True,
                }
            changed = True
        if changed:
            db_json.save_db()


#roles and permissions (read side; updates are story #23)

def get_all_roles() -> list[dict]:
    with db_json.DB_LOCK:
        return [
            {"role_id": role, "role_name": role, "permissions": list(permissions)}
            for role, permissions in db_json.DB["role_permissions"].items()
        ]


def get_role_permissions(role_id: str) -> dict:
    with db_json.DB_LOCK:
        permissions = db_json.DB["role_permissions"].get(role_id)
    if permissions is None:
        raise NotFound("Role not found")
    return {"role_id": role_id, "role_name": role_id, "permissions": list(permissions)}


def update_role_permissions(role_id: str, permissions: list[str], performed_by=None) -> dict:
    """Replace a role's permission list (#23). Only permissions the app defines are accepted, and
    the change is rolled back if saving fails.
    """
    with db_json.DB_LOCK:
        if role_id not in db_json.DB["role_permissions"]:
            raise NotFound("Role not found")

        # Only permissions defined by the application can be assigned.
        allowed = {p for perms in DEFAULT_ROLE_PERMISSIONS.values() for p in perms}
        invalid = set(permissions) - allowed
        if invalid:
            raise ValueError(f"Unknown permissions: {sorted(invalid)}")

        cleaned = sorted(set(permissions))
        previous = db_json.DB["role_permissions"][role_id]
        db_json.DB["role_permissions"][role_id] = cleaned
        entry = audit_service.new_audit_entry(
            "ROLE_PERMISSIONS_UPDATED", performed_by, role=role_id,
            previous_permissions=previous, new_permissions=cleaned,
        )
        db_json.DB["audit_logs"][entry["audit_id"]] = entry
        try:
            db_json.save_db()
        except Exception:
            db_json.DB["role_permissions"][role_id] = previous
            db_json.DB["audit_logs"].pop(entry["audit_id"], None)
            raise
    return {"role_id": role_id, "role_name": role_id, "permissions": cleaned}



# ---- asset categories and reference values -----------------------------

def get_asset_categories() -> list[dict]:
    """All asset categories, ordered by ID."""
    with db_json.DB_LOCK:
        return sorted((deepcopy(c) for c in db_json.DB["asset_categories"].values()),
                      key=lambda c: c["category_id"])


def create_asset_category(name: str, code: str, description: str | None, performed_by=None) -> dict:
    """Add an asset category (reference data). Codes are unique ignoring case and stored in upper
    case.
    """
    with db_json.DB_LOCK:
        categories = db_json.DB["asset_categories"]
        if any(c["code"].casefold() == code.casefold() for c in categories.values()):
            raise Conflict("Category code already exists")
        category_id = max((c["category_id"] for c in categories.values()), default=0) + 1
        record = {
            "category_id": category_id, "name": name, "code": code.upper(),
            "description": description, "is_active": True,
        }
        categories[str(category_id)] = record
        try:
            db_json.save_db()
        except Exception:
            categories.pop(str(category_id), None)
            raise
    audit_service.record_event("ASSET_CATEGORY_CREATED", performed_by, category_id=category_id)
    return deepcopy(record)


def update_asset_category(category_id: int, updates: dict, performed_by=None) -> dict:
    """Change a category's fields. Fields left as None are not changed; on a save error the old
    values are put back.
    """
    with db_json.DB_LOCK:
        category = db_json.DB["asset_categories"].get(str(category_id))
        if category is None:
            raise NotFound("Asset category not found")
        previous = deepcopy(category)
        category.update({k: v for k, v in updates.items() if v is not None})
        try:
            db_json.save_db()
        except Exception:
            category.clear()
            category.update(previous)
            raise
    audit_service.record_event("ASSET_CATEGORY_UPDATED", performed_by, category_id=category_id)
    return deepcopy(category)


def get_asset_statuses() -> list[dict]:
    """The fixed list of asset statuses, used by drop-downs and validation."""
    return [{"value": status} for status in ASSET_STATUSES]


# ---- backup (#27) ---------------------------------------------------------

def _backup_dir() -> Path:
    """Backups live in a `backups` folder next to the database file."""
    return Path(db_json.DB_FILE_PATH).parent / "backups"


def _checksum(db_snapshot: dict, users: list) -> str:
    """SHA-256 over a canonical JSON form, so any edit or damage to a backup file is detected."""
    canonical = json.dumps({"db": db_snapshot, "users": users}, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _summary(document: dict) -> dict:
    """Short description of a backup (no data), safe to list or print."""
    return {
        "backup_id": document["backup_id"],
        "created_at": document["created_at"],
        "created_by": document.get("created_by"),
        "checksum": document["checksum"],
        "collections": {name: len(items) for name, items in document["db"].items()},
        "user_count": len(document["users"]),
    }


def create_backup(user_repository, performed_by=None) -> dict:
    """Write a full copy of the database and users (#27). Written to a .tmp file then renamed, so a
    crash never leaves half a backup.
    """
    now = datetime.now(timezone.utc)
    backup_id = f"BKP-{now.strftime('%Y%m%dT%H%M%SZ')}-{uuid4().hex[:6].upper()}"
    with db_json.DB_LOCK:
        db_snapshot = deepcopy(db_json.DB)
    users = [user.to_dict() for user in user_repository.get_all()]
    document = {
        "backup_id": backup_id,
        "created_at": now.isoformat(),
        "created_by": str(performed_by) if performed_by is not None else None,
        "format_version": 1,
        "db": db_snapshot,
        "users": users,
        "checksum": _checksum(db_snapshot, users),
    }
    folder = _backup_dir()
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{backup_id}.json"
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=2)
    temporary.replace(path)
    audit_service.record_event("SYSTEM_BACKUP_CREATED", performed_by, backup_id=backup_id)
    return _summary(document)


def _read_backup(backup_id: str) -> dict:
    """Load a backup file by ID, refusing anything that isn't a well-formed backup ID."""
    if not BACKUP_ID_PATTERN.fullmatch(backup_id or ""):
        raise NotFound("Backup not found")
    path = _backup_dir() / f"{backup_id}.json"
    if not path.exists():
        raise NotFound("Backup not found")
    try:
        with path.open("r", encoding="utf-8") as handle:
            document = json.load(handle)
    except json.JSONDecodeError as exc:
        raise BackupInvalid("Backup file is not valid JSON") from exc
    return document


def list_backups() -> list[dict]:
    """Summaries of every readable backup; damaged files are skipped rather than breaking the list.
    """
    folder = _backup_dir()
    if not folder.exists():
        return []
    results = []
    for path in sorted(folder.glob("BKP-*.json")):
        try:
            results.append(_summary(_read_backup(path.stem)))
        except (BackupInvalid, NotFound, KeyError):
            continue
    return results


def validate_backup(document: dict) -> None:
    """Check the shape and checksum before restoring, so a damaged file can't replace good data."""
    if not isinstance(document, dict):
        raise BackupInvalid("Backup root must be an object")
    db_snapshot, users = document.get("db"), document.get("users")
    if not isinstance(db_snapshot, dict) or not isinstance(users, list):
        raise BackupInvalid("Backup is missing its data sections")
    for name, items in db_snapshot.items():
        if not isinstance(items, dict):
            raise BackupInvalid(f"Collection {name} must be an object")
    if document.get("checksum") != _checksum(db_snapshot, users):
        raise BackupInvalid("Backup checksum does not match - file may be damaged or edited")


def _replace_all_data(document: dict, user_repository) -> None:
    """Swap the live database and users file for the backup's copy, all or nothing.

    The database and the users file are two separate files, so if saving either
    one fails, both are put back as they were (the bug found in testing was a
    half-finished restore).
    """
    from models.user import User

    with db_json.DB_LOCK:
        previous = deepcopy(db_json.DB)
        previous_users = user_repository.get_all()
        restored = deepcopy(document["db"])
        for name in db_json.COLLECTIONS:
            restored.setdefault(name, {})  # older backups may lack newer collections
        db_json.DB.clear()
        db_json.DB.update(restored)
        try:
            db_json.save_db()
            user_repository.replace_all(User.from_dict(record) for record in document["users"])
        except Exception:
            db_json.DB.clear()
            db_json.DB.update(previous)
            db_json.save_db()
            user_repository.replace_all(previous_users)
            raise


def restore_backup(backup_id: str, user_repository, performed_by=None) -> dict:
    """Restore a backup (#28) after checking it, keeping a safety backup of the current state
    first.
    """
    document = _read_backup(backup_id)
    validate_backup(document)

    # Take a safety copy first so a bad restore can itself be undone.
    safety = create_backup(user_repository, performed_by=performed_by)
    _replace_all_data(document, user_repository)

    audit_service.record_event("SYSTEM_RESTORED", performed_by, backup_id=backup_id,
                               safety_backup_id=safety["backup_id"])
    result = _summary(document)
    result["safety_backup_id"] = safety["backup_id"]
    return result
