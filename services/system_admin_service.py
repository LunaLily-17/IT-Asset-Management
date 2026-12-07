"""System Administrator: role permissions, reference data, backup and restore.

This shared setup adds exceptions, default roles/categories, and reference-data
helpers. Backup and restore are added in later stories.
"""
from copy import deepcopy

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
