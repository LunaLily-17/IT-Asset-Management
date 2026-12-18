"""Views over the audit trail for the Auditor
"""
import csv
import io
import json
import re
from copy import deepcopy
from datetime import date, datetime, timezone
from pathlib import Path
from uuid import uuid4

from database import db_json
from database.user_repository import default_users_file

# Fields every audit entry should have (#33).
REQUIRED_FIELDS = ("audit_id", "event_type", "timestamp", "performed_by")
# Extra fields that particular kinds of event are expected to carry (#33).
EVENT_REQUIRED_FIELDS = {
    "ASSET_": ("asset_id",),
    "MAINTENANCE_": ("asset_id",),
    "USER_": ("target_user_id",),
}
SENSITIVE_WORDS = ("password", "token", "secret", "hash")

ASSET_CHANGE_PREFIXES = ("ASSET_", "MAINTENANCE_", "LICENCE_")
ACCOUNT_EVENTS = ("USER_CREATED", "USER_UPDATED", "USER_ROLE_ASSIGNED", "USER_DEACTIVATED",
                  "USER_PASSWORD_SET", "USER_REACTIVATED", "USER_ACTIVATED", "USER_DELETED",
                  "USER_LOCKED", "USER_UNLOCKED", "ACCOUNT_LOCKED", "ACCOUNT_UNLOCKED")
CUSTODY_EVENTS = ("ASSET_ASSIGNED", "ASSET_RETURNED", "ASSET_TRANSFERRED")

BASE_COLUMNS = ("audit_id", "timestamp", "event_type", "performed_by")
DETAIL_COLUMNS = ("asset_id", "employee_id", "assignment_id", "target_user_id", "category_id",
                  "role", "backup_id")


def utc_now():
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# Reading the stored data (copies only)
# ---------------------------------------------------------------------------

def _snapshot():
    """Deep copies of the collections the Auditor reads, taken under the lock."""
    with db_json.DB_LOCK:
        return {name: deepcopy(db_json.DB.get(name) or {}) for name in (
            "audit_logs", "hardware_assets", "software_assets", "asset_assignments",
            "asset_status_history", "employees")}


def _accounts():
    """{user_id (str): username} from the users file, read without changing it."""
    path = Path(default_users_file())
    if not path.exists():
        return {}
    try:
        records = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(records, list):
        return {}
    return {str(r.get("user_id")): str(r.get("username")) for r in records
            if isinstance(r, dict) and r.get("user_id") is not None}


def account_label(value, accounts=None):
    """'2 (win)' when the ID belongs to a known account, otherwise the stored value."""
    if value in (None, ""):
        return "(missing)"
    accounts = _accounts() if accounts is None else accounts
    name = accounts.get(str(value))
    return f"{value} ({name})" if name else str(value)


def _sort_key(entry):
    return (_normalise_stamp(entry.get("timestamp")) or "", str(entry.get("audit_id") or ""),
            entry.get("_position", 0))


def all_entries(newest_first=True):
    """Copies of every stored audit entry. Entries that are not dicts are kept and marked,
    so the incomplete-entry check (#33) can still report them."""
    raw = _snapshot()["audit_logs"]
    items = raw.items() if isinstance(raw, dict) else enumerate(raw if isinstance(raw, list) else [])
    entries = []
    for position, (key, value) in enumerate(items):
        if isinstance(value, dict):
            entry = deepcopy(value)
        else:
            entry = {"_malformed": True, "_value": value}
        entry["_key"] = str(key)
        entry["_position"] = position
        entries.append(entry)
    entries.sort(key=_sort_key, reverse=newest_first)
    return entries


def _normalise_stamp(value):
    """Sortable UTC form of a timestamp, or None if it can't be read as a date/time."""
    parsed = parse_timestamp(value)
    return parsed.isoformat() if parsed else None


def parse_timestamp(value):
    """Parse an ISO timestamp (with or without a zone) or a YYYY-MM-DD date. None if invalid."""
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, date):
        parsed = datetime(value.year, value.month, value.day)
    elif isinstance(value, str) and value.strip():
        text = value.strip().replace("Z", "+00:00")
        try:
            parsed = datetime.fromisoformat(text)
        except ValueError:
            return None
    else:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def format_timestamp(value):
    parsed = parse_timestamp(value)
    if parsed is None:
        return "(missing)" if value in (None, "") else f"(invalid: {value})"
    return parsed.strftime("%Y-%m-%d %H:%M:%S")


def _second(value):
    parsed = parse_timestamp(value)
    return parsed.replace(microsecond=0) if parsed else None


def affected_record(entry):
    """Short description of the record an entry is about (#29)."""
    parts = []
    if entry.get("asset_id"):
        parts.append(f"asset {entry['asset_id']}")
    if entry.get("employee_id"):
        if entry.get("from_employee_id"):
            parts.append(f"employee {entry['from_employee_id']} -> {entry['employee_id']}")
        else:
            parts.append(f"employee {entry['employee_id']}")
    if entry.get("target_user_id") is not None:
        parts.append(f"user {entry['target_user_id']}")
    if entry.get("assignment_id"):
        parts.append(f"assignment {entry['assignment_id']}")
    for key, label in (("category_id", "category"), ("role", "role"), ("backup_id", "backup"),
                       ("licence_id", "licence"), ("maintenance_id", "maintenance"),
                       ("username", "username")):
        if entry.get(key) not in (None, "") and not (key == "role" and entry.get("event_type") != "ROLE_PERMISSIONS_UPDATED"):
            parts.append(f"{label} {entry[key]}")
    return "; ".join(parts) if parts else "-"


def display_rows(entries):
    """Rows for the audit tables: timestamp, user, action and affected record (#29)."""
    accounts = _accounts()
    rows = []
    for entry in entries:
        if entry.get("_malformed"):
            rows.append({"when": "(invalid)", "user": "(invalid)", "action": "(invalid entry)",
                         "affected": repr(entry.get("_value"))[:60], "audit_id": entry.get("_key")})
            continue
        rows.append({
            "when": format_timestamp(entry.get("timestamp")),
            "user": account_label(entry.get("performed_by"), accounts),
            "action": entry.get("event_type") or "(missing)",
            "affected": affected_record(entry),
            "audit_id": entry.get("audit_id") or "(missing)",
        })
    return rows


def entry_details(entry):
    """Every stored field of one entry, for inspection, with sensitive values hidden."""
    accounts = _accounts()
    shown = {}
    for key, value in entry.items():
        if key.startswith("_"):
            continue
        if any(word in key.lower() for word in SENSITIVE_WORDS):
            shown[key] = "(hidden)"
        elif key in ("performed_by", "target_user_id", "changed_by"):
            shown[key] = account_label(value, accounts)
        elif isinstance(value, (dict, list)):
            shown[key] = json.dumps(value, default=str, sort_keys=True)
        else:
            shown[key] = value
    return shown


def find_entry(audit_id):
    """One entry by its audit ID (or its storage key), or None."""
    wanted = str(audit_id or "").strip().casefold()
    for entry in all_entries():
        if str(entry.get("audit_id") or "").casefold() == wanted or entry["_key"].casefold() == wanted:
            return entry
    return None


# ---------------------------------------------------------------------------
# #29 view audit logs
# ---------------------------------------------------------------------------

def view_logs(limit=None):
    """Audit entries, newest first (#29). Returns (entries, total)."""
    entries = all_entries(newest_first=True)
    return (entries[:limit] if limit else entries), len(entries)


# ---------------------------------------------------------------------------
# #30 search and filter
# ---------------------------------------------------------------------------

def resolve_user(value):
    """Turn a user ID or username into the set of IDs/names that identify that user."""
    text = str(value or "").strip()
    if not text:
        return None
    accounts = _accounts()
    ids = {text}
    for user_id, username in accounts.items():
        if text.casefold() in (user_id.casefold(), username.casefold()):
            ids.update({user_id, username})
    return {i.casefold() for i in ids}


def matches_filters(entry, user=None, action=None, asset=None, date_from=None, date_to=None,
                    audit_ids=None):
    """Filters are combined with AND. 'user' matches the responsible account (ID or username);
    'action' matches the event type exactly or as a substring (e.g. USER matches USER_CREATED)."""
    if entry.get("_malformed"):
        return False
    if user:
        ids = resolve_user(user) if isinstance(user, str) else user
        if str(entry.get("performed_by", "")).casefold() not in ids:
            return False
    if action:
        event = str(entry.get("event_type") or "").upper()
        wanted = str(action).strip().upper()
        if wanted != event and wanted not in event:
            return False
    if asset:
        if str(entry.get("asset_id") or "").casefold() != str(asset).strip().casefold():
            return False
    if date_from or date_to:
        stamp = parse_timestamp(entry.get("timestamp"))
        if stamp is None:
            return False  # an entry without a readable date can't be placed in the range
        day = stamp.date()
        if date_from and day < date_from:
            return False
        if date_to and day > date_to:
            return False
    if audit_ids:
        wanted_ids = {str(i).strip().casefold() for i in audit_ids}
        if str(entry.get("audit_id") or "").casefold() not in wanted_ids:
            return False
    return True


def check_date_range(date_from, date_to):
    if date_from and date_to and date_to < date_from:
        raise ValueError("The 'to' date is before the 'from' date.")


def search_logs(user=None, action=None, asset=None, date_from=None, date_to=None, audit_ids=None):
    """Matching entries, newest first (#30). An empty list means no results."""
    check_date_range(date_from, date_to)
    filters = dict(user=user, action=action, asset=asset, date_from=date_from, date_to=date_to,
                   audit_ids=audit_ids)
    if isinstance(filters["user"], str):
        filters["user"] = resolve_user(filters["user"])
    return [e for e in all_entries(newest_first=True) if matches_filters(e, **filters)]


def describe_filters(user=None, action=None, asset=None, date_from=None, date_to=None, audit_ids=None):
    """Human-readable list of the filters/period used, for reports and exports (#35, #36)."""
    used = []
    if user:
        used.append(f"user = {user}")
    if action:
        used.append(f"action = {action}")
    if asset:
        used.append(f"asset = {asset}")
    if date_from or date_to:
        used.append(f"period = {date_from.isoformat() if date_from else 'start'} to "
                    f"{date_to.isoformat() if date_to else 'today'}")
    if audit_ids:
        used.append("audit IDs = " + ", ".join(audit_ids))
    return used or ["none (all audit records)"]


# ---------------------------------------------------------------------------
# #31 asset record changes
# ---------------------------------------------------------------------------

def _pair_changes(entry):
    """Before/after pairs stored in an audit entry, as (field, before, after) tuples."""
    pairs = []
    changes = entry.get("changes")
    if isinstance(changes, dict):
        for field, change in changes.items():
            if isinstance(change, dict):
                before = change.get("old", change.get("before", change.get("previous")))
                after = change.get("new", change.get("after"))
            else:
                before, after = None, change
            pairs.append((str(field), before, after))
    for key in entry:
        match = re.match(r"^(?:previous|old|before)_(.+)$", key)
        if match:
            field = match.group(1)
            for prefix in ("new_", "after_", "current_"):
                if prefix + field in entry:
                    pairs.append((field, entry[key], entry[prefix + field]))
                    break
    if isinstance(entry.get("before"), dict) or isinstance(entry.get("after"), dict):
        before, after = entry.get("before") or {}, entry.get("after") or {}
        for field in sorted(set(before) | set(after)):
            pairs.append((field, before.get(field), after.get(field)))
    return pairs


def _inferred_change(entry):
    """Status change implied by the event type, where the entry stores no before/after."""
    event = str(entry.get("event_type") or "")
    return {
        "ASSET_REGISTERED": ("status", None, "Available (registered)"),
        "ASSET_ASSIGNED": ("status", "Available", "Assigned"),
    }.get(event)


def asset_changes(asset_id):
    """Changes to one asset record (#31): audit events about the asset plus the status
    history, each with the available before/after values, responsible account and time.
    Returns None if the asset is unknown and has no history."""
    wanted = str(asset_id or "").strip().casefold()
    snap = _snapshot()
    assets = {**snap["hardware_assets"], **snap["software_assets"]}
    known = next((a for a in assets if str(a).casefold() == wanted), None)
    accounts = _accounts()
    rows = []
    seen_status = set()
    for entry in all_entries(newest_first=False):
        if entry.get("_malformed") or str(entry.get("asset_id") or "").casefold() != wanted:
            continue
        event = str(entry.get("event_type") or "")
        if not event.startswith(ASSET_CHANGE_PREFIXES) and event:
            continue
        pairs = _pair_changes(entry)
        note = ""
        if not pairs and _inferred_change(entry):
            pairs = [_inferred_change(entry)]
            note = "inferred from event type"
        if not pairs:
            pairs = [("-", None, None)]
            note = "before/after values not recorded"
        for field, before, after in pairs:
            if field == "status":
                seen_status.add((_second(entry.get("timestamp")), str(after)))
            rows.append({
                "timestamp": entry.get("timestamp"), "when": format_timestamp(entry.get("timestamp")),
                "action": event or "(missing)", "field": field,
                "before": "(not recorded)" if before is None else before,
                "after": _after_text(entry, after),
                "by": account_label(entry.get("performed_by"), accounts),
                "note": note, "audit_id": entry.get("audit_id"),
            })
    for hist in snap["asset_status_history"].values():
        if not isinstance(hist, dict) or str(hist.get("asset_id") or "").casefold() != wanted:
            continue
        if (_second(hist.get("changed_at")), str(hist.get("new_status"))) in seen_status:
            continue  # already shown from the audit entry written at the same time
        rows.append({
            "timestamp": hist.get("changed_at"), "when": format_timestamp(hist.get("changed_at")),
            "action": f"STATUS_HISTORY ({hist.get('source') or 'status'})", "field": "status",
            "before": hist.get("previous_status", "(not recorded)"),
            "after": hist.get("new_status", "(not recorded)"),
            "by": account_label(hist.get("changed_by"), accounts),
            "note": hist.get("reason") or "", "audit_id": hist.get("history_id"),
        })
    if known is None and not rows:
        return None
    rows.sort(key=lambda r: _normalise_stamp(r["timestamp"]) or "")
    return {"asset_id": known or asset_id, "asset": assets.get(known), "changes": rows}


def _after_text(entry, after):
    if after is not None:
        return after
    if entry.get("event_type") == "ASSET_TRANSFERRED":
        return f"held by {entry.get('employee_id')} (from {entry.get('from_employee_id')})"
    if entry.get("event_type") == "ASSET_RETURNED":
        return f"returned by {entry.get('employee_id')}" + (
            f", condition {entry['condition']}" if entry.get("condition") else "")
    return "(not recorded)"


# ---------------------------------------------------------------------------
# #32 user account activity
# ---------------------------------------------------------------------------

def account_activity(user=None):
    """Account creation, updates, role changes and deactivation (#32), oldest first.
    With 'user' (ID or username) only events about or by that account are returned."""
    ids = resolve_user(user) if user else None
    accounts = _accounts()
    rows = []
    for entry in all_entries(newest_first=False):
        if entry.get("_malformed"):
            continue
        event = str(entry.get("event_type") or "")
        if event not in ACCOUNT_EVENTS and not (event.startswith("USER_") and event != "USER_"):
            continue
        target = entry.get("target_user_id")
        if ids and str(target if target is not None else "").casefold() not in ids \
                and str(entry.get("performed_by", "")).casefold() not in ids:
            continue
        change = ""
        if entry.get("previous_role") or entry.get("new_role"):
            change = f"role {entry.get('previous_role', '?')} -> {entry.get('new_role', '?')}"
        elif event == "USER_CREATED" and entry.get("role"):
            change = f"created as {entry['role']}"
        rows.append({
            "when": format_timestamp(entry.get("timestamp")),
            "action": event,
            "account": account_label(target, accounts) if target is not None else "(missing)",
            "by": account_label(entry.get("performed_by"), accounts),
            "change": change or "-",
            "audit_id": entry.get("audit_id") or "(missing)",
        })
    return rows


# ---------------------------------------------------------------------------
# #33 incomplete audit entries
# ---------------------------------------------------------------------------

def missing_fields(entry):
    """Required fields that are missing or empty in one entry (#33)."""
    if entry.get("_malformed"):
        return ["whole entry (not a record)"]
    missing = [f for f in REQUIRED_FIELDS if entry.get(f) in (None, "")
               or (isinstance(entry.get(f), str) and not entry.get(f).strip())]
    if "timestamp" not in missing and parse_timestamp(entry.get("timestamp")) is None:
        missing.append("timestamp (invalid)")
    event = str(entry.get("event_type") or "")
    for prefix, fields in EVENT_REQUIRED_FIELDS.items():
        if event.startswith(prefix):
            missing.extend(f for f in fields if entry.get(f) in (None, ""))
    if event in CUSTODY_EVENTS and entry.get("employee_id") in (None, ""):
        missing.append("employee_id")
    return missing


def incomplete_entries():
    """Entries missing required audit fields (#33), newest first."""
    found = []
    for entry in all_entries(newest_first=True):
        missing = missing_fields(entry)
        if missing:
            found.append({"entry": entry, "audit_id": entry.get("audit_id") or entry["_key"],
                          "when": format_timestamp(entry.get("timestamp")),
                          "action": entry.get("event_type") or "(missing)",
                          "missing_fields": ", ".join(missing)})
    return found


# ---------------------------------------------------------------------------
# #34 trace allocation and returns
# ---------------------------------------------------------------------------

def _parse_day(value):
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, str) and value.strip():
        try:
            return date.fromisoformat(value.strip()[:10])
        except ValueError:
            return None
    return None


def custody_trail(asset_id):
    """Assignment and return history of one asset (#34), with date problems flagged.
    Returns None when the asset is unknown and has no assignments or events."""
    wanted = str(asset_id or "").strip().casefold()
    snap = _snapshot()
    assets = {**snap["hardware_assets"], **snap["software_assets"]}
    known = next((a for a in assets if str(a).casefold() == wanted), None)
    accounts = _accounts()
    today = utc_now().date()
    assignments = [a for a in snap["asset_assignments"].values()
                   if isinstance(a, dict) and str(a.get("asset_id") or "").casefold() == wanted]
    assignments.sort(key=lambda a: (str(a.get("assignment_date") or ""), str(a.get("created_at") or "")))
    rows, problems = [], []
    spans = []
    for a in assignments:
        flags = []
        start, end = _parse_day(a.get("assignment_date")), _parse_day(a.get("return_date"))
        status = a.get("status")
        label = a.get("assignment_id") or "(no ID)"
        if not a.get("assignment_date"):
            flags.append("missing assignment date")
        elif start is None:
            flags.append(f"invalid assignment date '{a.get('assignment_date')}'")
        if a.get("return_date") and end is None:
            flags.append(f"invalid return/close date '{a.get('return_date')}'")
        if status in ("Returned", "Transferred") and not a.get("return_date"):
            flags.append(f"missing {'return' if status == 'Returned' else 'transfer'} date")
        if status == "Active" and a.get("return_date"):
            flags.append("active assignment has a return date")
        if start and end and end < start:
            flags.append("return/close date is before the assignment date")
        if start and start > today:
            flags.append("assignment date is in the future")
        if end and end > today:
            flags.append("return/close date is in the future")
        if not a.get("employee_id"):
            flags.append("missing employee")
        spans.append((start, end if status != "Active" else None, label, status))
        rows.append({
            "assignment_id": label, "employee_id": a.get("employee_id") or "(missing)",
            "assignment_date": a.get("assignment_date") or "(missing)",
            "return_date": a.get("return_date") or ("-" if status == "Active" else "(missing)"),
            "status": status or "(missing)",
            "by": account_label(a.get("assigned_by"), accounts),
            "closed_by": account_label(a.get("closed_by"), accounts) if a.get("closed_by") else "-",
            "flags": "; ".join(flags) if flags else "OK",
        })
        problems.extend(f"{label}: {flag}" for flag in flags)

    # Overlaps and ordering between assignments of the same asset.
    for i, (start_a, end_a, label_a, _) in enumerate(spans):
        for start_b, _, label_b, _ in spans[i + 1:]:
            if start_a and start_b and start_b >= start_a and (end_a is None or start_b < end_a):
                problems.append(f"{label_b}: starts on {start_b} while {label_a} "
                                + ("is still active" if end_a is None else f"runs until {end_a}"))
    active = [s for s in spans if s[3] == "Active"]
    if len(active) > 1:
        problems.append(f"{len(active)} assignments are active at the same time")

    events = []
    for entry in all_entries(newest_first=False):
        if entry.get("_malformed") or str(entry.get("asset_id") or "").casefold() != wanted:
            continue
        if entry.get("event_type") not in CUSTODY_EVENTS:
            continue
        events.append({
            "when": format_timestamp(entry.get("timestamp")), "action": entry.get("event_type"),
            "employee_id": (f"{entry.get('from_employee_id')} -> {entry.get('employee_id')}"
                            if entry.get("from_employee_id") else entry.get("employee_id") or "(missing)"),
            "assignment_id": entry.get("assignment_id") or "(missing)",
            "by": account_label(entry.get("performed_by"), accounts),
            "audit_id": entry.get("audit_id") or "(missing)",
        })
    assignment_ids = {a.get("assignment_id") for a in assignments}
    for event in events:
        if event["assignment_id"] != "(missing)" and event["assignment_id"] not in assignment_ids:
            problems.append(f"{event['audit_id']}: {event['action']} refers to assignment "
                            f"{event['assignment_id']}, which is not stored")
    counted = {name: sum(1 for e in events if e["action"] == name) for name in CUSTODY_EVENTS}
    if counted["ASSET_ASSIGNED"] + counted["ASSET_TRANSFERRED"] < len(assignments) and assignments:
        problems.append(f"{len(assignments)} assignment record(s) but only "
                        f"{counted['ASSET_ASSIGNED']} assign and {counted['ASSET_TRANSFERRED']} "
                        "transfer event(s) in the audit log")
    closed_returns = sum(1 for a in assignments if a.get("status") == "Returned")
    if counted["ASSET_RETURNED"] < closed_returns:
        problems.append(f"{closed_returns} returned assignment(s) but only "
                        f"{counted['ASSET_RETURNED']} return event(s) in the audit log")
    if known is None and not rows and not events:
        return None
    return {"asset_id": known or asset_id, "asset": assets.get(known), "assignments": rows,
            "events": events, "problems": problems}


# ---------------------------------------------------------------------------
# #35 audit report
# ---------------------------------------------------------------------------

def generate_report(requested_by=None, **filters):
    """Report of the selected entries with the filters/period used (#35). Read-only."""
    entries = search_logs(**filters)
    by_type = {}
    for entry in entries:
        key = str(entry.get("event_type") or "(missing)")
        by_type[key] = by_type.get(key, 0) + 1
    incomplete = [e for e in entries if missing_fields(e)]
    stamps = sorted(s for s in (_normalise_stamp(e.get("timestamp")) for e in entries) if s)
    return {
        "report_id": f"RPT-{uuid4().hex[:12].upper()}",
        "generated_at": utc_now().isoformat(),
        "generated_by": account_label(requested_by) if requested_by is not None else None,
        "filters_used": describe_filters(**filters),
        "total_entries": len(entries),
        "first_entry": format_timestamp(stamps[0]) if stamps else None,
        "last_entry": format_timestamp(stamps[-1]) if stamps else None,
        "events_by_type": dict(sorted(by_type.items())),
        "incomplete_entries": len(incomplete),
        "entries": entries,
    }


def report_text(report):
    """Plain-text version of a report, for saving to a file (#35)."""
    lines = [
        "IT Asset Management - Audit Report",
        f"Report ID    : {report['report_id']}",
        f"Generated at : {format_timestamp(report['generated_at'])} UTC",
        f"Generated by : {report['generated_by'] or '-'}",
        "Filters/period used: " + "; ".join(report["filters_used"]),
        f"Entries      : {report['total_entries']}",
    ]
    if report["first_entry"]:
        lines.append(f"Covering     : {report['first_entry']} to {report['last_entry']} UTC")
    lines.append(f"Incomplete entries: {report['incomplete_entries']}")
    lines.append("")
    lines.append("Events by type:")
    for event, count in report["events_by_type"].items():
        lines.append(f"  {event:<32} {count}")
    lines.append("")
    lines.append("Entries (oldest first):")
    rows = display_rows(list(reversed(report["entries"])))
    lines.append(f"  {'When (UTC)':<19}  {'User':<16}  {'Action':<26}  {'Affected record':<40}  Audit ID")
    for row in rows:
        lines.append(f"  {row['when']:<19}  {row['user']:<16}  {row['action']:<26}  "
                     f"{row['affected']:<40}  {row['audit_id']}")
    if not rows:
        lines.append("  (no matching entries)")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# #36 export
# ---------------------------------------------------------------------------

def _safe(value):
    if isinstance(value, (dict, list)):
        return json.dumps(value, sort_keys=True, default=str)
    return "" if value is None else value


def export_columns(entries):
    columns = list(BASE_COLUMNS)
    for column in DETAIL_COLUMNS:
        if any(e.get(column) not in (None, "") for e in entries):
            columns.append(column)
    extra = sorted({k for e in entries for k in e
                    if k not in columns and not k.startswith("_")
                    and not any(word in k.lower() for word in SENSITIVE_WORDS)})
    return columns + extra


def export_records(entries, fmt="csv"):
    """Serialise the given entries as CSV or JSON text (#36). Only these entries are
    included, so records outside the selection (the permitted scope) never appear."""
    entries = [e for e in entries if not e.get("_malformed")]
    columns = export_columns(entries)
    if fmt == "json":
        clean = [{c: e.get(c) for c in columns if c in e} for e in entries]
        return json.dumps(clean, indent=2, default=str)
    if fmt != "csv":
        raise ValueError("Format must be csv or json.")
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(columns)
    for entry in entries:
        writer.writerow([_safe(entry.get(c)) for c in columns])
    return buffer.getvalue()


def save_text(path, text):
    """Write an export or report file (never the database)."""
    path = Path(path)
    if path.exists() and path.is_dir():
        raise ValueError(f"{path} is a folder.")
    if path.parent and not path.parent.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# #37 asset record consistency
# ---------------------------------------------------------------------------

def _issue(kind, record_id, detail):
    return {"type": kind, "record_id": record_id, "detail": detail}


def check_consistency():
    """Find asset records that disagree with each other (#37). Read-only."""
    snap = _snapshot()
    assets = {**snap["hardware_assets"], **snap["software_assets"]}
    employees = snap["employees"]
    assignments = [a for a in snap["asset_assignments"].values() if isinstance(a, dict)]
    issues = []
    active_by_asset = {}
    for a in assignments:
        if a.get("status") != "Active":
            continue
        asset_id, employee_id = a.get("asset_id"), a.get("employee_id")
        active_by_asset.setdefault(asset_id, []).append(a)
        label = a.get("assignment_id") or "(no ID)"
        if asset_id not in assets:
            issues.append(_issue("ASSIGNMENT_FOR_MISSING_ASSET", label,
                                 f"Active assignment points at unknown asset {asset_id}"))
        if employee_id not in employees:
            issues.append(_issue("ASSIGNMENT_FOR_MISSING_EMPLOYEE", label,
                                 f"Active assignment points at unknown employee {employee_id}"))
        elif employees[employee_id].get("status") not in (None, "Active"):
            issues.append(_issue("ACTIVE_ASSIGNMENT_INACTIVE_EMPLOYEE", label,
                                 f"Active assignment to {employee_id}, whose status is "
                                 f"{employees[employee_id].get('status')}"))
    for asset_id, asset in sorted(assets.items(), key=lambda kv: str(kv[0])):
        if not isinstance(asset, dict):
            issues.append(_issue("INVALID_ASSET_RECORD", asset_id, "Asset record is not valid"))
            continue
        active = active_by_asset.get(asset_id, [])
        status, holder = asset.get("status"), asset.get("assigned_employee_id")
        if len(active) > 1:
            issues.append(_issue("MULTIPLE_ACTIVE_ASSIGNMENTS", asset_id,
                                 f"{len(active)} active assignments: " + ", ".join(
                                     str(a.get("assignment_id")) for a in active)))
        if active and status != "Assigned":
            issues.append(_issue("ACTIVE_ASSIGNMENT_STATUS_MISMATCH", asset_id,
                                 f"Asset is marked {status} but has an active assignment "
                                 f"({active[0].get('assignment_id')})"))
        if status == "Assigned" and not active:
            issues.append(_issue("ASSIGNED_WITHOUT_ASSIGNMENT", asset_id,
                                 "Asset is marked Assigned but has no active assignment"))
        if active and holder and holder != active[0].get("employee_id"):
            issues.append(_issue("HOLDER_MISMATCH", asset_id,
                                 f"Asset lists holder {holder}, active assignment says "
                                 f"{active[0].get('employee_id')}"))
        if active and not holder:
            issues.append(_issue("HOLDER_MISSING", asset_id,
                                 f"Asset has an active assignment to {active[0].get('employee_id')} "
                                 "but lists no holder"))
        if not active and holder:
            issues.append(_issue("HOLDER_WITHOUT_ASSIGNMENT", asset_id,
                                 f"Asset lists holder {holder} but has no active assignment"))
    return issues
