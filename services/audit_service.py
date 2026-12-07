"""Audit trail helper used by System Administrator actions.

This file only covers writing events. Auditor read views are a separate role.
"""
from datetime import datetime, timezone
from uuid import uuid4

from database import db_json


def utc_now() -> datetime:
    """Current time in UTC; all audit timestamps use it so they sort correctly."""
    return datetime.now(timezone.utc)


def new_audit_entry(event_type: str, performed_by: str | int | None, **details) -> dict:
    """Build an audit record without saving it (callers save it with their own change)."""
    audit_id = f"AUD-{uuid4().hex.upper()}"
    entry = {
        "audit_id": audit_id,
        "event_type": event_type,
        "performed_by": str(performed_by) if performed_by is not None else None,
        "timestamp": utc_now().isoformat(),
    }
    entry.update({key: value for key, value in details.items() if value is not None})
    return entry


def record_event(event_type: str, performed_by: str | int | None, **details) -> dict:
    """Append an audit record and persist it straight away."""
    entry = new_audit_entry(event_type, performed_by, **details)
    with db_json.DB_LOCK:
        db_json.DB["audit_logs"][entry["audit_id"]] = entry
        try:
            db_json.save_db()
        except Exception:
            db_json.DB["audit_logs"].pop(entry["audit_id"], None)
            raise
    return entry
