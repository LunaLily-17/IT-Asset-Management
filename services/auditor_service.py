"""Read-only views over the audit trail for the Auditor """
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


REQUIRED_FIELDS = ("audit_id", "event_type", "timestamp", "performed_by")


EVENT_REQUIRED_FIELDS = {
    "ASSET_": ("asset_id",),
    "MAINTENANCE_": ("asset_id",),
    "USER_": ("target_user_id",),
}

SENSITIVE_WORDS = ("password", "token", "secret", "hash")

ASSET_CHANGE_PREFIXES = ("ASSET_", "MAINTENANCE_", "LICENCE_")
ACCOUNT_EVENTS = (
    "USER_CREATED", "USER_UPDATED", "USER_ROLE_ASSIGNED", "USER_DEACTIVATED",
    "USER_PASSWORD_SET", "USER_REACTIVATED", "USER_ACTIVATED", "USER_DELETED",
    "USER_LOCKED", "USER_UNLOCKED", "ACCOUNT_LOCKED", "ACCOUNT_UNLOCKED",
)
CUSTODY_EVENTS = ("ASSET_ASSIGNED", "ASSET_RETURNED", "ASSET_TRANSFERRED")

BASE_COLUMNS = ("audit_id", "timestamp", "event_type", "performed_by")
DETAIL_COLUMNS = ("asset_id", "employee_id", "assignment_id", "target_user_id",
                  "category_id", "role", "backup_id")


def utc_now():
    return datetime.now(timezone.utc)


def _snapshot():
    names = ("audit_logs", "hardware_assets", "software_assets", "asset_assignments",
             "asset_status_history", "employees")
    with db_json.DB_LOCK:
        return {name: deepcopy(db_json.DB.get(name) or {}) for name in names}


def _accounts():
    path = Path(default_users_file())
    if not path.exists():
        return {}
    try:
        records = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(records, list):
        return {}

    result = {}
    for r in records:
        if isinstance(r, dict) and r.get("user_id") is not None:
            result[str(r["user_id"])] = str(r.get("username"))
    return result


def account_label(value, accounts=None):
    if value in (None, ""):
        return "(missing)"
    if accounts is None:
        accounts = _accounts()
    name = accounts.get(str(value))
    return f"{value} ({name})" if name else str(value)


def _sort_key(entry):
    stamp = _normalise_stamp(entry.get("timestamp")) or ""
    return (stamp, str(entry.get("audit_id") or ""), entry.get("_position", 0))


def all_entries(newest_first=True):
    raw = _snapshot()["audit_logs"]
    if isinstance(raw, dict):
        items = raw.items()
    elif isinstance(raw, list):
        items = enumerate(raw)
    else:
        items = []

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
    parsed = parse_timestamp(value)
    return parsed.isoformat() if parsed else None


def parse_timestamp(value):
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
        if value in (None, ""):
            return "(missing)"
        return f"(invalid: {value})"
    return parsed.strftime("%Y-%m-%d %H:%M:%S")


def _second(value):
    parsed = parse_timestamp(value)
    return parsed.replace(microsecond=0) if parsed else None


def affected_record(entry):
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

    other_keys = (("category_id", "category"), ("role", "role"), ("backup_id", "backup"),
                  ("licence_id", "licence"), ("maintenance_id", "maintenance"),
                  ("username", "username"))
    for key, label in other_keys:
        value = entry.get(key)
        if value in (None, ""):
            continue

        if key == "role" and entry.get("event_type") != "ROLE_PERMISSIONS_UPDATED":
            continue
        parts.append(f"{label} {value}")

    return "; ".join(parts) if parts else "-"


def display_rows(entries):
    accounts = _accounts()
    rows = []
    for entry in entries:
        if entry.get("_malformed"):
            rows.append({
                "when": "(invalid)",
                "user": "(invalid)",
                "action": "(invalid entry)",
                "affected": repr(entry.get("_value"))[:60],
                "audit_id": entry.get("_key"),
            })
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
    wanted = str(audit_id or "").strip().casefold()
    for entry in all_entries():
        if str(entry.get("audit_id") or "").casefold() == wanted:
            return entry
        if entry["_key"].casefold() == wanted:
            return entry
    return None


def view_logs(limit=None):
    entries = all_entries(newest_first=True)
    shown = entries[:limit] if limit else entries
    return shown, len(entries)


def resolve_user(value):
    text = str(value or "").strip()
    if not text:
        return None

    ids = {text}
    for user_id, username in _accounts().items():
        if text.casefold() in (user_id.casefold(), username.casefold()):
            ids.add(user_id)
            ids.add(username)
    return {i.casefold() for i in ids}


def matches_filters(entry, user=None, action=None, asset=None,
                    date_from=None, date_to=None, audit_ids=None):
    if entry.get("_malformed"):
        return False

    if user:
        ids = resolve_user(user) if isinstance(user, str) else user
        if str(entry.get("performed_by", "")).casefold() not in ids:
            return False

    if action:
        event = str(entry.get("event_type") or "").upper()
        wanted = str(action).strip().upper()
        if wanted not in event:
            return False

    if asset:
        entry_asset = str(entry.get("asset_id") or "").casefold()
        if entry_asset != str(asset).strip().casefold():
            return False

    if date_from or date_to:
        stamp = parse_timestamp(entry.get("timestamp"))
        if stamp is None:
            return False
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
    check_date_range(date_from, date_to)


    if isinstance(user, str):
        user = resolve_user(user)

    return [
        e for e in all_entries(newest_first=True)
        if matches_filters(e, user=user, action=action, asset=asset,
                           date_from=date_from, date_to=date_to, audit_ids=audit_ids)
    ]


def describe_filters(user=None, action=None, asset=None, date_from=None, date_to=None,
                     audit_ids=None):
    used = []
    if user:
        used.append(f"user = {user}")
    if action:
        used.append(f"action = {action}")
    if asset:
        used.append(f"asset = {asset}")
    if date_from or date_to:
        start = date_from.isoformat() if date_from else "start"
        end = date_to.isoformat() if date_to else "today"
        used.append(f"period = {start} to {end}")
    if audit_ids:
        used.append("audit IDs = " + ", ".join(audit_ids))
    return used or ["none (all audit records)"]


def _pair_changes(entry):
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
        if not match:
            continue
        field = match.group(1)
        for prefix in ("new_", "after_", "current_"):
            if prefix + field in entry:
                pairs.append((field, entry[key], entry[prefix + field]))
                break


    if isinstance(entry.get("before"), dict) or isinstance(entry.get("after"), dict):
        before = entry.get("before") or {}
        after = entry.get("after") or {}
        for field in sorted(set(before) | set(after)):
            pairs.append((field, before.get(field), after.get(field)))

    return pairs


def _inferred_change(entry):
    guesses = {
        "ASSET_REGISTERED": ("status", None, "Available (registered)"),
        "ASSET_ASSIGNED": ("status", "Available", "Assigned"),
    }
    return guesses.get(str(entry.get("event_type") or ""))


def _after_text(entry, after):
    if after is not None:
        return after

    event = entry.get("event_type")
    if event == "ASSET_TRANSFERRED":
        return f"held by {entry.get('employee_id')} (from {entry.get('from_employee_id')})"
    if event == "ASSET_RETURNED":
        text = f"returned by {entry.get('employee_id')}"
        if entry.get("condition"):
            text += f", condition {entry['condition']}"
        return text
    return "(not recorded)"


def asset_changes(asset_id):
    wanted = str(asset_id or "").strip().casefold()
    snap = _snapshot()
    assets = {**snap["hardware_assets"], **snap["software_assets"]}
    known = next((a for a in assets if str(a).casefold() == wanted), None)
    accounts = _accounts()

    rows = []
    seen_status = set()

    for entry in all_entries(newest_first=False):
        if entry.get("_malformed"):
            continue
        if str(entry.get("asset_id") or "").casefold() != wanted:
            continue

        event = str(entry.get("event_type") or "")
        if event and not event.startswith(ASSET_CHANGE_PREFIXES):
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
                "timestamp": entry.get("timestamp"),
                "when": format_timestamp(entry.get("timestamp")),
                "action": event or "(missing)",
                "field": field,
                "before": "(not recorded)" if before is None else before,
                "after": _after_text(entry, after),
                "by": account_label(entry.get("performed_by"), accounts),
                "note": note,
                "audit_id": entry.get("audit_id"),
            })


    for hist in snap["asset_status_history"].values():
        if not isinstance(hist, dict):
            continue
        if str(hist.get("asset_id") or "").casefold() != wanted:
            continue
        if (_second(hist.get("changed_at")), str(hist.get("new_status"))) in seen_status:
            continue
        rows.append({
            "timestamp": hist.get("changed_at"),
            "when": format_timestamp(hist.get("changed_at")),
            "action": f"STATUS_HISTORY ({hist.get('source') or 'status'})",
            "field": "status",
            "before": hist.get("previous_status", "(not recorded)"),
            "after": hist.get("new_status", "(not recorded)"),
            "by": account_label(hist.get("changed_by"), accounts),
            "note": hist.get("reason") or "",
            "audit_id": hist.get("history_id"),
        })

    if known is None and not rows:
        return None

    rows.sort(key=lambda r: _normalise_stamp(r["timestamp"]) or "")
    return {"asset_id": known or asset_id, "asset": assets.get(known), "changes": rows}


def account_activity(user=None):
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
        if ids:
            target_text = str(target if target is not None else "").casefold()
            actor_text = str(entry.get("performed_by", "")).casefold()
            if target_text not in ids and actor_text not in ids:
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


def missing_fields(entry):
    if entry.get("_malformed"):
        return ["whole entry (not a record)"]

    missing = []
    for field in REQUIRED_FIELDS:
        value = entry.get(field)
        if value in (None, "") or (isinstance(value, str) and not value.strip()):
            missing.append(field)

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
    found = []
    for entry in all_entries(newest_first=True):
        missing = missing_fields(entry)
        if not missing:
            continue
        found.append({
            "entry": entry,
            "audit_id": entry.get("audit_id") or entry["_key"],
            "when": format_timestamp(entry.get("timestamp")),
            "action": entry.get("event_type") or "(missing)",
            "missing_fields": ", ".join(missing),
        })
    return found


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
    wanted = str(asset_id or "").strip().casefold()
    snap = _snapshot()
    assets = {**snap["hardware_assets"], **snap["software_assets"]}
    known = next((a for a in assets if str(a).casefold() == wanted), None)
    accounts = _accounts()
    today = utc_now().date()

    assignments = [
        a for a in snap["asset_assignments"].values()
        if isinstance(a, dict) and str(a.get("asset_id") or "").casefold() == wanted
    ]
    assignments.sort(key=lambda a: (str(a.get("assignment_date") or ""),
                                    str(a.get("created_at") or "")))

    rows = []
    problems = []
    spans = []

    for a in assignments:
        flags = []
        start = _parse_day(a.get("assignment_date"))
        end = _parse_day(a.get("return_date"))
        status = a.get("status")
        label = a.get("assignment_id") or "(no ID)"

        if not a.get("assignment_date"):
            flags.append("missing assignment date")
        elif start is None:
            flags.append(f"invalid assignment date '{a.get('assignment_date')}'")

        if a.get("return_date") and end is None:
            flags.append(f"invalid return/close date '{a.get('return_date')}'")

        if status in ("Returned", "Transferred") and not a.get("return_date"):
            kind = "return" if status == "Returned" else "transfer"
            flags.append(f"missing {kind} date")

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
            "assignment_id": label,
            "employee_id": a.get("employee_id") or "(missing)",
            "assignment_date": a.get("assignment_date") or "(missing)",
            "return_date": a.get("return_date") or ("-" if status == "Active" else "(missing)"),
            "status": status or "(missing)",
            "by": account_label(a.get("assigned_by"), accounts),
            "closed_by": account_label(a.get("closed_by"), accounts) if a.get("closed_by") else "-",
            "flags": "; ".join(flags) if flags else "OK",
        })
        problems.extend(f"{label}: {flag}" for flag in flags)


    for i, (start_a, end_a, label_a, _) in enumerate(spans):
        for start_b, _, label_b, _ in spans[i + 1:]:
            if not (start_a and start_b):
                continue
            if start_b >= start_a and (end_a is None or start_b < end_a):
                if end_a is None:
                    reason = "is still active"
                else:
                    reason = f"runs until {end_a}"
                problems.append(f"{label_b}: starts on {start_b} while {label_a} {reason}")

    active = [s for s in spans if s[3] == "Active"]
    if len(active) > 1:
        problems.append(f"{len(active)} assignments are active at the same time")


    events = []
    for entry in all_entries(newest_first=False):
        if entry.get("_malformed"):
            continue
        if str(entry.get("asset_id") or "").casefold() != wanted:
            continue
        if entry.get("event_type") not in CUSTODY_EVENTS:
            continue

        if entry.get("from_employee_id"):
            employee = f"{entry.get('from_employee_id')} -> {entry.get('employee_id')}"
        else:
            employee = entry.get("employee_id") or "(missing)"

        events.append({
            "when": format_timestamp(entry.get("timestamp")),
            "action": entry.get("event_type"),
            "employee_id": employee,
            "assignment_id": entry.get("assignment_id") or "(missing)",
            "by": account_label(entry.get("performed_by"), accounts),
            "audit_id": entry.get("audit_id") or "(missing)",
        })


    assignment_ids = {a.get("assignment_id") for a in assignments}
    for event in events:
        ref = event["assignment_id"]
        if ref != "(missing)" and ref not in assignment_ids:
            problems.append(f"{event['audit_id']}: {event['action']} refers to assignment "
                            f"{ref}, which is not stored")

    counted = {name: sum(1 for e in events if e["action"] == name) for name in CUSTODY_EVENTS}

    if assignments and counted["ASSET_ASSIGNED"] + counted["ASSET_TRANSFERRED"] < len(assignments):
        problems.append(f"{len(assignments)} assignment record(s) but only "
                        f"{counted['ASSET_ASSIGNED']} assign and {counted['ASSET_TRANSFERRED']} "
                        "transfer event(s) in the audit log")

    returned = sum(1 for a in assignments if a.get("status") == "Returned")
    if counted["ASSET_RETURNED"] < returned:
        problems.append(f"{returned} returned assignment(s) but only "
                        f"{counted['ASSET_RETURNED']} return event(s) in the audit log")

    if known is None and not rows and not events:
        return None

    return {
        "asset_id": known or asset_id,
        "asset": assets.get(known),
        "assignments": rows,
        "events": events,
        "problems": problems,
    }


def generate_report(requested_by=None, **filters):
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
    lines.append(f"  {'When (UTC)':<19}  {'User':<16}  {'Action':<26}  "
                 f"{'Affected record':<40}  Audit ID")

    rows = display_rows(list(reversed(report["entries"])))
    for row in rows:
        lines.append(f"  {row['when']:<19}  {row['user']:<16}  {row['action']:<26}  "
                     f"{row['affected']:<40}  {row['audit_id']}")
    if not rows:
        lines.append("  (no matching entries)")

    return "\n".join(lines) + "\n"


def _safe(value):
    if isinstance(value, (dict, list)):
        return json.dumps(value, sort_keys=True, default=str)
    return "" if value is None else value


def export_columns(entries):
    columns = list(BASE_COLUMNS)

    for column in DETAIL_COLUMNS:
        if any(e.get(column) not in (None, "") for e in entries):
            columns.append(column)


    extra = set()
    for e in entries:
        for key in e:
            if key in columns or key.startswith("_"):
                continue
            if any(word in key.lower() for word in SENSITIVE_WORDS):
                continue
            extra.add(key)

    return columns + sorted(extra)


def export_records(entries, fmt="csv"):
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
    path = Path(path)
    if path.is_dir():
        raise ValueError(f"{path} is a folder.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _issue(kind, record_id, detail):
    return {"type": kind, "record_id": record_id, "detail": detail}


def check_consistency():
    snap = _snapshot()
    assets = {**snap["hardware_assets"], **snap["software_assets"]}
    employees = snap["employees"]
    assignments = [a for a in snap["asset_assignments"].values() if isinstance(a, dict)]

    issues = []
    active_by_asset = {}


    for a in assignments:
        if a.get("status") != "Active":
            continue

        asset_id = a.get("asset_id")
        employee_id = a.get("employee_id")
        label = a.get("assignment_id") or "(no ID)"
        active_by_asset.setdefault(asset_id, []).append(a)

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
        status = asset.get("status")
        holder = asset.get("assigned_employee_id")

        if len(active) > 1:
            ids = ", ".join(str(a.get("assignment_id")) for a in active)
            issues.append(_issue("MULTIPLE_ACTIVE_ASSIGNMENTS", asset_id,
                                 f"{len(active)} active assignments: {ids}"))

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