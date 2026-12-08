"""Helpers for recording System Administrator audit events.

"""

from datetime import datetime, timezone
from uuid import uuid4

from database import db_json


def utc_now() -> datetime:
    """Return the current UTC timestamp so audit entries stay in a consistent order."""
    return datetime.now(timezone.utc)


def new_audit_entry(event_type: str, performed_by: str | int | None, **details) -> dict:

    audit_id = f"AUD-{uuid4().hex.upper()}"
    entry: dict = {
        "audit_id": audit_id,
        "event_type": event_type,
        "performed_by": str(performed_by) if performed_by is not None else None,
        "timestamp": utc_now().isoformat(),
    }

    # Omit None values so records stay compact and only carry populated context
    extra_fields = {key: value for key, value in details.items() if value is not None}
    entry.update(extra_fields)
    return entry


def record_event(event_type: str, performed_by: str | int | None, **details) -> dict:
    """Create an audit entry and save it to `audit_logs` right away."""
    entry = new_audit_entry(event_type, performed_by, **details)

    with db_json.DB_LOCK:
        audit_logs = db_json.DB["audit_logs"]
        entry_id = entry["audit_id"]
        audit_logs[entry_id] = entry

        try:
            db_json.save_db()
        except Exception:
            # Roll back the in-memory entry if saving to disk fails
            audit_logs.pop(entry_id, None)
            raise

    return entry