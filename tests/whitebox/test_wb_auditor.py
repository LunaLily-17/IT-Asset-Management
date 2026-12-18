"""White-box tests for the Auditor's read-only views."""
import copy
import csv
import io
import json
from datetime import date

import pytest

from database import db_json
from services import auditor_service as auditor

A = "services/auditor_service.py::"


def put_entry(audit_id, event_type="ASSET_REGISTERED", performed_by="2",
              timestamp="2026-12-10T09:00:00+00:00", key=None, **details):
    entry = {"audit_id": audit_id, "event_type": event_type, "performed_by": performed_by,
             "timestamp": timestamp}
    entry.update(details)
    with db_json.DB_LOCK:
        db_json.DB["audit_logs"][key or audit_id] = entry
        db_json.save_db()
    return entry


def put(collection, key, record):
    with db_json.DB_LOCK:
        db_json.DB[collection][key] = record
        db_json.save_db()


def asset(asset_id, status="Available", holder=None, title="Laptop"):
    return {"asset_id": asset_id, "title": title, "category": "Hardware", "status": status,
            "assigned_employee_id": holder}


def assignment(assignment_id, asset_id, employee_id="E001", start="2026-12-01", end=None,
               status="Active"):
    record = {"assignment_id": assignment_id, "asset_id": asset_id, "employee_id": employee_id,
              "assignment_date": start, "status": status, "assigned_by": "2",
              "created_at": "2026-12-01T08:00:00+00:00"}
    if end:
        record["return_date"] = end
    return record


@pytest.fixture
def logs(seeded):
    """Five well-formed entries spread over users, actions, assets and dates."""
    put_entry("AUD-1", "LOGIN_SUCCEEDED", "2", "2026-12-01T08:00:00+00:00")
    put_entry("AUD-2", "ASSET_REGISTERED", "2", "2026-12-02T08:00:00+00:00", asset_id="HW-1")
    put_entry("AUD-3", "ASSET_ASSIGNED", "2", "2026-12-05T08:00:00+00:00", asset_id="HW-1",
              employee_id="E001", assignment_id="ASG-1")
    put_entry("AUD-4", "USER_CREATED", "1", "2026-12-07T08:00:00+00:00", target_user_id=6,
              role="Employee")
    put_entry("AUD-5", "ASSET_RETURNED", "2", "2026-12-09T08:00:00+00:00", asset_id="HW-2",
              employee_id="E002", assignment_id="ASG-2")
    return seeded


def ids(entries):
    return [e.get("audit_id") for e in entries]


# ---- reading and display ------------------------------------------------

def test_all_entries_newest_first_and_copies(logs, rec):
    """Entries come back newest first, and changing a returned copy doesn't touch the DB."""
    entries = auditor.all_entries()
    entries[0]["event_type"] = "CHANGED"
    got = ids(auditor.all_entries())
    rec(A + "all_entries", "5 entries", ["AUD-5", "AUD-4", "AUD-3", "AUD-2", "AUD-1"], got)
    assert got == ["AUD-5", "AUD-4", "AUD-3", "AUD-2", "AUD-1"]
    assert db_json.DB["audit_logs"]["AUD-5"]["event_type"] == "ASSET_RETURNED"


def test_all_entries_keeps_malformed(logs, rec):
    put("audit_logs", "AUD-X", "not a record")
    malformed = [e for e in auditor.all_entries() if e.get("_malformed")]
    rec(A + "all_entries", "non-dict entry", "kept and marked", len(malformed))
    assert len(malformed) == 1 and auditor.missing_fields(malformed[0]) == ["whole entry (not a record)"]


def test_timestamp_parsing_and_format(data_dir, rec):
    got = (auditor.format_timestamp("2026-12-10T09:00:00+00:00"),
           auditor.format_timestamp("2026-12-10T11:00:00+02:00"),
           auditor.format_timestamp(None), auditor.format_timestamp("yesterday"),
           auditor.parse_timestamp(date(2026, 12, 1)).date())
    expected = ("2026-12-10 09:00:00", "2026-12-10 09:00:00", "(missing)", "(invalid: yesterday)",
                date(2026, 12, 1))
    rec(A + "format_timestamp / parse_timestamp", "UTC, +02:00, None, bad text, date", expected, got)
    assert got == expected


def test_account_label(seeded, rec):
    got = (auditor.account_label("2"), auditor.account_label(None), auditor.account_label("seed"))
    rec(A + "account_label", "2, None, seed", ("2 (win)", "(missing)", "seed"), got)
    assert got == ("2 (win)", "(missing)", "seed")


def test_display_rows_show_time_user_action_and_record(logs, rec):
    """#29: each row has the timestamp, user, action and affected record."""
    rows = auditor.display_rows(auditor.view_logs()[0])
    by_id = {r["audit_id"]: r for r in rows}
    rec(A + "display_rows", "AUD-3", "time, 2 (win), ASSET_ASSIGNED, asset/employee/assignment",
        by_id["AUD-3"])
    assert by_id["AUD-3"] == {"when": "2026-12-05 08:00:00", "user": "2 (win)",
                              "action": "ASSET_ASSIGNED",
                              "affected": "asset HW-1; employee E001; assignment ASG-1",
                              "audit_id": "AUD-3"}
    assert by_id["AUD-4"]["affected"] == "user 6"
    assert by_id["AUD-1"]["affected"] == "-"


def test_affected_record_transfer_and_other_fields(data_dir, rec):
    got = (auditor.affected_record({"event_type": "ASSET_TRANSFERRED", "asset_id": "HW-1",
                                    "from_employee_id": "E001", "employee_id": "E002"}),
           auditor.affected_record({"event_type": "ROLE_PERMISSIONS_UPDATED", "role": "Auditor"}),
           auditor.affected_record({"event_type": "SYSTEM_RESTORED", "backup_id": "BKP-1"}))
    rec(A + "affected_record", "transfer, role permissions, restore", "from -> to, role, backup", got)
    assert got == ("asset HW-1; employee E001 -> E002", "role Auditor", "backup BKP-1")


def test_entry_details_hides_sensitive_fields(logs, rec):
    put_entry("AUD-S", "USER_PASSWORD_SET", "1", target_user_id=6, password_hash="abc")
    shown = auditor.entry_details(auditor.find_entry("aud-s"))
    rec(A + "entry_details / find_entry", "AUD-S with password_hash", "hash hidden, user labelled", shown)
    assert shown["password_hash"] == "(hidden)" and shown["performed_by"] == "1 (tino)"
    assert auditor.find_entry("AUD-NONE") is None


def test_view_logs_limit(logs, rec):
    shown, total = auditor.view_logs(limit=2)
    rec(A + "view_logs", "limit 2", "2 shown of 5", (ids(shown), total))
    assert ids(shown) == ["AUD-5", "AUD-4"] and total == 5


# ---- #30 search and filter ----------------------------------------------

@pytest.mark.parametrize("filters, expected", [
    ({"user": "win"}, ["AUD-5", "AUD-3", "AUD-2", "AUD-1"]),
    ({"user": "1"}, ["AUD-4"]),
    ({"user": "TINO"}, ["AUD-4"]),
    ({"action": "asset_assigned"}, ["AUD-3"]),
    ({"action": "ASSET"}, ["AUD-5", "AUD-3", "AUD-2"]),
    ({"asset": "hw-1"}, ["AUD-3", "AUD-2"]),
    ({"date_from": date(2026, 12, 5), "date_to": date(2026, 12, 7)}, ["AUD-4", "AUD-3"]),
    ({"user": "win", "asset": "HW-2"}, ["AUD-5"]),
    ({"action": "NOPE"}, []),
    ({"audit_ids": ["AUD-2", "aud-4"]}, ["AUD-4", "AUD-2"]),
])
def test_search_filters(logs, rec, filters, expected):
    got = ids(auditor.search_logs(**filters))
    rec(A + "search_logs", filters, expected, got)
    assert got == expected


def test_search_reversed_dates_rejected(logs, rec):
    with pytest.raises(ValueError):
        auditor.search_logs(date_from=date(2026, 12, 9), date_to=date(2026, 12, 1))
    rec(A + "check_date_range", "from 9 Dec, to 1 Dec", "ValueError", "ValueError")


def test_search_by_date_skips_unreadable_timestamps(logs, rec):
    put_entry("AUD-BAD", "LOGIN_FAILED", "1", "not a date")
    got = ids(auditor.search_logs(date_from=date(2026, 12, 1)))
    rec(A + "search_logs", "date range with an unreadable timestamp", "AUD-BAD excluded", got)
    assert "AUD-BAD" not in got and len(got) == 5


def test_describe_filters(data_dir, rec):
    got = (auditor.describe_filters(),
           auditor.describe_filters(user="win", date_from=date(2026, 12, 1)))
    rec(A + "describe_filters", "none; user + from", "none (...); user and period", got)
    assert got[0] == ["none (all audit records)"]
    assert got[1] == ["user = win", "period = 2026-12-01 to today"]


# ---- #31 asset record changes -------------------------------------------

def test_asset_changes_before_after(logs, rec):
    put_entry("AUD-6", "ASSET_UPDATED", "2", "2026-12-06T08:00:00+00:00", asset_id="HW-1",
              changes={"location": {"old": "Office", "new": "Lab"}, "title": {"old": "A", "new": "B"}})
    put_entry("AUD-7", "ASSET_STATUS_CHANGED", "2", "2026-12-08T08:00:00+00:00", asset_id="HW-1",
              previous_status="Available", new_status="Under Maintenance")
    put("hardware_assets", "HW-1", asset("HW-1"))
    result = auditor.asset_changes("hw-1")
    rows = [(r["action"], r["field"], r["before"], r["after"], r["by"]) for r in result["changes"]]
    rec(A + "asset_changes", "HW-1 with update and status change", "before/after per field", rows)
    assert ("ASSET_UPDATED", "location", "Office", "Lab", "2 (win)") in rows
    assert ("ASSET_UPDATED", "title", "A", "B", "2 (win)") in rows
    assert ("ASSET_STATUS_CHANGED", "status", "Available", "Under Maintenance", "2 (win)") in rows
    assert ("ASSET_ASSIGNED", "status", "Available", "Assigned", "2 (win)") in rows


def test_asset_changes_uses_status_history_once(logs, rec):
    put("hardware_assets", "HW-1", asset("HW-1"))
    put("asset_status_history", "HIS-1", {"history_id": "HIS-1", "asset_id": "HW-1",
                                          "previous_status": "Assigned", "new_status": "Available",
                                          "reason": "Returned in Good condition", "changed_by": "2",
                                          "changed_at": "2026-12-09T08:00:00+00:00", "source": "return"})
    put_entry("AUD-8", "ASSET_ASSIGNED", "2", "2026-12-03T08:00:00+00:00", asset_id="HW-1")
    put("asset_status_history", "HIS-2", {"history_id": "HIS-2", "asset_id": "HW-1",
                                          "previous_status": "Available", "new_status": "Assigned",
                                          "changed_by": "2", "changed_at": "2026-12-03T08:00:00.5+00:00"})
    actions = [r["action"] for r in auditor.asset_changes("HW-1")["changes"]]
    rec(A + "asset_changes", "history for return + duplicate of assignment", "return history once", actions)
    assert actions.count("STATUS_HISTORY (return)") == 1
    assert not any(a.startswith("STATUS_HISTORY") and a != "STATUS_HISTORY (return)" for a in actions)


def test_asset_changes_unknown_asset(logs, rec):
    got = (auditor.asset_changes("HW-NONE"), auditor.asset_changes("HW-2")["changes"][0]["after"])
    rec(A + "asset_changes", "unknown asset; HW-2 return", "None; returned by E002", got)
    assert got[0] is None and got[1] == "returned by E002"


# ---- #32 user account activity ------------------------------------------

def test_account_activity(logs, rec):
    put_entry("AUD-9", "USER_ROLE_ASSIGNED", "1", "2026-12-08T08:00:00+00:00", target_user_id=6,
              previous_role="Employee", new_role="Auditor")
    put_entry("AUD-10", "USER_DEACTIVATED", "1", "2026-12-09T08:00:00+00:00", target_user_id=6)
    rows = auditor.account_activity()
    got = [(r["action"], r["account"], r["by"], r["change"]) for r in rows]
    rec(A + "account_activity", "all accounts", "USER_* events only, with responsible account", got)
    assert [r[0] for r in got] == ["USER_CREATED", "USER_ROLE_ASSIGNED", "USER_DEACTIVATED"]
    assert got[1] == ("USER_ROLE_ASSIGNED", "6", "1 (tino)", "role Employee -> Auditor")
    assert [r["action"] for r in auditor.account_activity("6")] == [
        "USER_CREATED", "USER_ROLE_ASSIGNED", "USER_DEACTIVATED"]
    assert auditor.account_activity("win") == []


# ---- #33 incomplete entries ---------------------------------------------

def test_incomplete_entries(logs, rec):
    put_entry("AUD-M1", "ASSET_ASSIGNED", None, "2026-12-01T10:00:00+00:00")
    put_entry("AUD-M2", "USER_UPDATED", "1", "bad", key="AUD-M2")
    db_json.DB["audit_logs"]["AUD-M2"].pop("audit_id")
    put_entry("AUD-M3", "", "1")
    found = {f["audit_id"]: f["missing_fields"] for f in auditor.incomplete_entries()}
    rec(A + "incomplete_entries / missing_fields", "3 broken entries among 8", "their missing fields", found)
    assert found == {"AUD-M1": "performed_by, asset_id, employee_id",
                     "AUD-M2": "audit_id, timestamp (invalid), target_user_id",
                     "AUD-M3": "event_type"}


def test_complete_log_has_no_incomplete_entries(logs, rec):
    got = auditor.incomplete_entries()
    rec(A + "incomplete_entries", "5 complete entries", "[]", got)
    assert got == []


# ---- #34 allocation and returns -----------------------------------------

def test_custody_trail_flags_bad_dates(logs, rec):
    put("hardware_assets", "HW-1", asset("HW-1"))
    put("asset_assignments", "ASG-1", assignment("ASG-1", "HW-1", end="2026-11-20", status="Returned"))
    put("asset_assignments", "ASG-3", assignment("ASG-3", "HW-1", start=None, status="Returned"))
    put("asset_assignments", "ASG-4", assignment("ASG-4", "HW-1", start="2026-12-03", end="2026-12-04"))
    trail = auditor.custody_trail("HW-1")
    flags = {r["assignment_id"]: r["flags"] for r in trail["assignments"]}
    rec(A + "custody_trail", "return before assignment; missing dates; active with return date",
        "flags per assignment", (flags, trail["problems"]))
    assert flags["ASG-1"] == "return/close date is before the assignment date"
    assert "missing assignment date" in flags["ASG-3"] and "missing return date" in flags["ASG-3"]
    assert flags["ASG-4"] == "active assignment has a return date"
    assert [e["action"] for e in trail["events"]] == ["ASSET_ASSIGNED"]


def test_custody_trail_clean_and_unknown(logs, rec):
    put("hardware_assets", "HW-1", asset("HW-1", "Assigned", "E001"))
    put("asset_assignments", "ASG-1", assignment("ASG-1", "HW-1"))
    clean = auditor.custody_trail("HW-1")["problems"]
    rec(A + "custody_trail", "one active assignment with its event; unknown asset", "[]; None",
        (clean, auditor.custody_trail("HW-NONE")))
    assert clean == [] and auditor.custody_trail("HW-NONE") is None


def test_custody_trail_overlap_and_missing_event(logs, rec):
    put("hardware_assets", "HW-1", asset("HW-1"))
    put("asset_assignments", "ASG-1", assignment("ASG-1", "HW-1", start="2026-12-01"))
    put("asset_assignments", "ASG-5", assignment("ASG-5", "HW-1", "E002", start="2026-12-02"))
    problems = auditor.custody_trail("HW-1")["problems"]
    rec(A + "custody_trail", "two active overlapping assignments", "overlap reported", problems)
    assert any("while ASG-1 is still active" in p for p in problems)
    assert "2 assignments are active at the same time" in problems


# ---- #35 report ---------------------------------------------------------

def test_generate_report(logs, rec):
    report = auditor.generate_report("5", action="ASSET")
    text = auditor.report_text(report)
    rec(A + "generate_report / report_text", "action ASSET", "3 entries, filter recorded",
        (report["total_entries"], report["filters_used"]))
    assert report["total_entries"] == 3 and report["filters_used"] == ["action = ASSET"]
    assert report["events_by_type"] == {"ASSET_ASSIGNED": 1, "ASSET_REGISTERED": 1, "ASSET_RETURNED": 1}
    assert report["generated_by"] == "5 (rohit)"
    assert "Filters/period used: action = ASSET" in text and "AUD-1" not in text


def test_report_empty_selection(logs, rec):
    report = auditor.generate_report("5", action="NOPE")
    rec(A + "generate_report", "no match", "0 entries", report["total_entries"])
    assert report["total_entries"] == 0 and "(no matching entries)" in auditor.report_text(report)


# ---- #36 export ---------------------------------------------------------

def test_export_csv_only_selected_records(logs, rec):
    selected = list(reversed(auditor.search_logs(asset="HW-1")))
    rows = list(csv.DictReader(io.StringIO(auditor.export_records(selected, "csv"))))
    rec(A + "export_records", "asset HW-1, csv", "only AUD-2 and AUD-3", [r["audit_id"] for r in rows])
    assert [r["audit_id"] for r in rows] == ["AUD-2", "AUD-3"]
    assert rows[1]["employee_id"] == "E001" and "LOGIN_SUCCEEDED" not in auditor.export_records(selected)


def test_export_json_and_sensitive_columns(logs, rec):
    put_entry("AUD-S", "USER_PASSWORD_SET", "1", target_user_id=6, password_hash="abc")
    text = auditor.export_records(auditor.search_logs(action="USER"), "json")
    data = json.loads(text)
    rec(A + "export_records", "USER events, json", "no password_hash column", data)
    assert [d["audit_id"] for d in data] == ["AUD-S", "AUD-4"]
    assert all("password_hash" not in d for d in data)
    with pytest.raises(ValueError):
        auditor.export_records([], "xml")


def test_save_text(tmp_path, rec):
    path = auditor.save_text(tmp_path / "exports" / "a.csv", "x\n")
    rec(A + "save_text", "new folder", "file written", path.read_text())
    assert path.read_text() == "x\n"
    with pytest.raises(ValueError):
        auditor.save_text(tmp_path, "x")


# ---- #37 consistency ----------------------------------------------------

def test_consistency_available_with_active_assignment(seeded, rec):
    put("hardware_assets", "HW-1", asset("HW-1", "Available"))
    put("asset_assignments", "ASG-1", assignment("ASG-1", "HW-1"))
    kinds = [i["type"] for i in auditor.check_consistency()]
    rec(A + "check_consistency", "Available asset with active assignment",
        "status mismatch + missing holder", kinds)
    assert kinds == ["ACTIVE_ASSIGNMENT_STATUS_MISMATCH", "HOLDER_MISSING"]


def test_consistency_other_issues(seeded, rec):
    put("hardware_assets", "HW-1", asset("HW-1", "Assigned", None))
    put("hardware_assets", "HW-2", asset("HW-2", "Available", "E002"))
    put("hardware_assets", "HW-3", asset("HW-3", "Assigned", "E002"))
    put("asset_assignments", "ASG-3", assignment("ASG-3", "HW-3", "E001"))
    put("asset_assignments", "ASG-4", assignment("ASG-4", "HW-3", "E001"))
    put("asset_assignments", "ASG-5", assignment("ASG-5", "HW-GONE", "E404"))
    kinds = sorted(i["type"] for i in auditor.check_consistency())
    rec(A + "check_consistency", "several inconsistent records", "each issue type listed", kinds)
    for kind in ("ASSIGNED_WITHOUT_ASSIGNMENT", "HOLDER_WITHOUT_ASSIGNMENT", "HOLDER_MISMATCH",
                 "MULTIPLE_ACTIVE_ASSIGNMENTS", "ASSIGNMENT_FOR_MISSING_ASSET",
                 "ASSIGNMENT_FOR_MISSING_EMPLOYEE"):
        assert kind in kinds


def test_consistency_clean(seeded, rec):
    put("hardware_assets", "HW-1", asset("HW-1", "Assigned", "E001"))
    put("software_assets", "SW-1", asset("SW-1"))
    put("asset_assignments", "ASG-1", assignment("ASG-1", "HW-1"))
    got = auditor.check_consistency()
    rec(A + "check_consistency", "consistent records", "[]", got)
    assert got == []


# ---- read-only ----------------------------------------------------------

def test_auditor_views_do_not_change_records(logs, rec, tmp_path):
    """Every Auditor function leaves the database and users file unchanged."""
    put("hardware_assets", "HW-1", asset("HW-1"))
    before = copy.deepcopy(db_json.DB)
    users_before = (tmp_path / "users.json").read_text()
    auditor.view_logs()
    auditor.search_logs(user="win")
    auditor.asset_changes("HW-1")
    auditor.account_activity()
    auditor.incomplete_entries()
    auditor.custody_trail("HW-1")
    report = auditor.generate_report("5")
    auditor.report_text(report)
    auditor.export_records(report["entries"])
    auditor.check_consistency()
    same = db_json.DB == before and (tmp_path / "users.json").read_text() == users_before
    rec(A + "all auditor views", "run every view", "DB and users unchanged", same)
    assert same
