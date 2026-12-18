"""Terminal tests for the Auditor stories.

Keyboard input is simulated by the cli fixture (see tests/conftest.py).
"""
import copy
import csv
import json

from database import db_json

from tests_support import PASSWORD

AUDITOR = ("rohit", PASSWORD)
ADMIN = ("tino", PASSWORD)


def put(collection, key, record):
    with db_json.DB_LOCK:
        db_json.DB[collection][key] = record
        db_json.save_db()


def entry(audit_id, event_type, performed_by="2", timestamp="2026-12-10T09:00:00+00:00", **details):
    record = {"audit_id": audit_id, "event_type": event_type, "performed_by": performed_by,
              "timestamp": timestamp}
    record.update(details)
    put("audit_logs", audit_id, record)


def sample_logs():
    entry("AUD-1", "LOGIN_SUCCEEDED", "2", "2026-12-01T08:00:00+00:00")
    entry("AUD-2", "ASSET_REGISTERED", "2", "2026-12-02T08:00:00+00:00", asset_id="HW-1")
    entry("AUD-3", "ASSET_ASSIGNED", "2", "2026-12-05T08:00:00+00:00", asset_id="HW-1",
          employee_id="E001", assignment_id="ASG-1")
    entry("AUD-4", "USER_CREATED", "1", "2026-12-07T08:00:00+00:00", target_user_id=6, role="Employee")
    entry("AUD-5", "USER_ROLE_ASSIGNED", "1", "2026-12-08T08:00:00+00:00", target_user_id=6,
          previous_role="Employee", new_role="Auditor")
    entry("AUD-6", "ASSET_RETURNED", "2", "2026-12-09T08:00:00+00:00", asset_id="HW-1",
          employee_id="E001", assignment_id="ASG-1")


def test_auditor_login_opens_auditor_menu(cli, rec):
    code, out = cli(*AUDITOR, "0", "x")
    rec("terminal/app.py::run_session", "rohit logs in", "Auditor menu shown", "Auditor - Rohit" in out)
    assert code == 0 and "Welcome, Rohit. You are logged in as Auditor." in out
    assert "Auditor - Rohit" in out and "Logged out rohit." in out
    for label in ("View audit logs (#29)", "Search and filter audit logs (#30)",
                  "Review asset record changes (#31)", "Review user account activity (#32)",
                  "Find incomplete audit entries (#33)", "Trace asset allocation and returns (#34)",
                  "Generate an audit report (#35)", "Export audit records (#36)",
                  "Check asset record consistency (#37)"):
        assert label in out


def test_other_roles_do_not_get_auditor_menu(cli, rec):
    _, out = cli(*ADMIN, "0", "x")
    rec("terminal/app.py::MENUS", "tino logs in", "no Auditor menu", "Auditor - " in out)
    assert "System Administrator - Tino Joseph" in out and "View audit logs (#29)" not in out


def test_invalid_menu_choice_and_exit(cli, rec):
    code, out = cli(*AUDITOR, "42", "x")
    rec("terminal/ui.py::run_menu", "42 then x", "range message, exit 0", code)
    assert "Please enter a number from 0 to 9, or x to exit." in out and code == 0


def test_view_audit_logs(cli, seeded, rec):
    """#29"""
    sample_logs()
    _, out = cli(*AUDITOR, "1", "", "AUD-3", "0", "x")
    rec("terminal/auditor.py::AuditorMenu.view_logs", "latest entries, inspect AUD-3",
        "table with time, user, action, record; details of AUD-3", "AUD-3" in out)
    assert "most recent of" in out and "When (UTC)" in out and "Affected record" in out
    assert "2 (win)" in out and "asset HW-1; employee E001; assignment ASG-1" in out
    assert "Audit entry AUD-3" in out and "Assignment id" in out


def test_view_audit_logs_unknown_id(cli, rec):
    # logging in writes one LOGIN_SUCCEEDED entry, so the log is never empty here
    _, out = cli(*AUDITOR, "1", "", "AUD-NOPE", "0", "x")
    rec("terminal/auditor.py::AuditorMenu.view_logs", "unknown audit ID", "not found message",
        "No audit entry has ID AUD-NOPE." in out)
    assert "No audit entry has ID AUD-NOPE." in out


def test_search_by_user_and_action(cli, seeded, rec):
    """#30"""
    sample_logs()
    _, out = cli(*AUDITOR, "2", "tino", "", "", "", "", "2", "win", "ASSIGNED", "HW-1", "", "", "0", "x")
    rec("terminal/auditor.py::AuditorMenu.search_logs", "user tino; win + ASSIGNED + HW-1",
        "2 entries; 1 entry", "matching" in out)
    assert "2 matching entries" in out and "1 matching entry (newest first)." in out


def test_search_no_results(cli, seeded, rec):
    sample_logs()
    _, out = cli(*AUDITOR, "2", "", "NOPE", "", "", "", "0", "x")
    rec("terminal/auditor.py::AuditorMenu.search_logs", "action NOPE", "no results message", "No results" in out)
    assert "No results: no audit entries match these filters." in out


def test_search_date_range_and_reversed_dates(cli, seeded, rec):
    sample_logs()
    _, out = cli(*AUDITOR, "2", "", "", "", "2026-12-05", "2026-12-07",
                 "2", "", "", "", "2026-12-07", "2026-12-05", "0", "x")
    rec("terminal/auditor.py::AuditorMenu.search_logs", "5-7 Dec; reversed range", "2 entries; error",
        "2 matching entries" in out)
    assert "2 matching entries" in out
    assert "Error: The 'to' date is before the 'from' date." in out


def test_search_cancel_with_b(cli, seeded, rec):
    _, out = cli(*AUDITOR, "2", "b", "0", "x")
    rec("terminal/ui.py::ask", "b at first filter", "Cancelled.", "Cancelled." in out)
    assert "Cancelled." in out


def test_asset_changes(cli, seeded, rec):
    """#31"""
    sample_logs()
    entry("AUD-7", "ASSET_UPDATED", "2", "2026-12-06T08:00:00+00:00", asset_id="HW-1",
          changes={"location": {"old": "Office", "new": "Lab"}})
    put("hardware_assets", "HW-1", {"asset_id": "HW-1", "title": "Dell", "status": "Available"})
    _, out = cli(*AUDITOR, "3", "HW-1", "3", "HW-NOPE", "0", "x")
    rec("terminal/auditor.py::AuditorMenu.asset_changes", "HW-1; unknown asset",
        "before Office / after Lab; not found message", "Lab" in out)
    assert "Changes to asset HW-1 (Dell, currently Available)" in out
    assert "Office" in out and "Lab" in out and "Responsible" in out
    assert "No asset or change history found for that asset ID." in out


def test_account_activity(cli, seeded, rec):
    """#32"""
    sample_logs()
    _, out = cli(*AUDITOR, "4", "", "4", "6", "4", "win", "0", "x")
    rec("terminal/auditor.py::AuditorMenu.account_activity", "all; account 6; win",
        "creation and role change by 1 (tino); none for win", "role Employee -> Auditor" in out)
    assert "USER_CREATED" in out and "role Employee -> Auditor" in out and "1 (tino)" in out
    assert "No account activity found for win." in out


def test_incomplete_entries(cli, seeded, rec):
    """#33"""
    sample_logs()
    _, clean = cli(*AUDITOR, "5", "", "0", "x")
    entry("AUD-BAD", "ASSET_ASSIGNED", None, "2026-12-01T10:00:00+00:00")
    _, out = cli(*AUDITOR, "5", "AUD-BAD", "0", "x")
    rec("terminal/auditor.py::AuditorMenu.incomplete", "clean log; one broken entry",
        "all complete; highlighted and inspected", "incomplete" in out)
    assert "audit entries have the required fields." in clean
    assert "1 of" in out and "are incomplete" in out
    assert "performed_by, asset_id, employee_id" in out
    assert "! Incomplete: missing performed_by, asset_id, employee_id" in out


def test_custody_trail(cli, seeded, rec):
    """#34"""
    sample_logs()
    put("hardware_assets", "HW-1", {"asset_id": "HW-1", "title": "Dell", "status": "Available"})
    put("asset_assignments", "ASG-1", {"assignment_id": "ASG-1", "asset_id": "HW-1", "employee_id": "E001",
                                       "assignment_date": "2026-12-05", "return_date": "2026-12-09",
                                       "status": "Returned", "assigned_by": "2"})
    _, clean = cli(*AUDITOR, "6", "HW-1", "0", "x")
    put("asset_assignments", "ASG-9", {"assignment_id": "ASG-9", "asset_id": "HW-1", "employee_id": "E002",
                                       "assignment_date": "2026-12-12", "return_date": "2026-12-01",
                                       "status": "Returned", "assigned_by": "2"})
    _, out = cli(*AUDITOR, "6", "HW-1", "6", "HW-NOPE", "0", "x")
    rec("terminal/auditor.py::AuditorMenu.custody", "HW-1 clean; HW-1 with bad dates; unknown",
        "no problems; flagged; not found", "inconsistent" in out)
    assert "Assignments for HW-1:" in clean and "No missing or inconsistent dates detected." in clean
    assert "ASSET_RETURNED" in clean
    assert "ASG-9: return/close date is before the assignment date" in out
    assert "No asset, assignments or allocation events found for that asset ID." in out


def test_report_for_period(cli, seeded, rec, tmp_path, monkeypatch):
    """#35"""
    sample_logs()
    monkeypatch.chdir(tmp_path)
    _, out = cli(*AUDITOR, "7", "", "", "", "2026-12-05", "2026-12-08", "", "y", "", "0", "x")
    reports = list((tmp_path / "exports").glob("RPT-*.txt"))
    rec("terminal/auditor.py::AuditorMenu.report", "period 5-8 Dec, save", "report with period, saved",
        len(reports))
    assert "Audit report" in out and "Filters/period used: period = 2026-12-05 to 2026-12-08" in out
    assert "Report saved to" in out and len(reports) == 1
    text = reports[0].read_text()
    assert "period = 2026-12-05 to 2026-12-08" in text and "AUD-3" in text and "AUD-1" not in text


def test_report_empty(cli, seeded, rec):
    _, out = cli(*AUDITOR, "7", "", "NOPE", "", "", "", "", "n", "0", "x")
    rec("terminal/auditor.py::AuditorMenu.report", "action NOPE", "empty report message", "empty" in out)
    assert "No results: no audit entries match, so the report is empty." in out


def test_export_csv_selected_only(cli, seeded, rec, tmp_path, monkeypatch):
    """#36"""
    sample_logs()
    monkeypatch.chdir(tmp_path)
    _, out = cli(*AUDITOR, "8", "", "", "HW-1", "", "", "", "csv", "", "0", "x")
    files = list((tmp_path / "exports").glob("audit-export-*.csv"))
    rows = list(csv.DictReader(files[0].open())) if files else []
    rec("terminal/auditor.py::AuditorMenu.export", "asset HW-1, csv", "only HW-1 records exported",
        [r["audit_id"] for r in rows])
    assert "Exported 3 record(s)" in out and "Records outside the selection were not included." in out
    assert [r["audit_id"] for r in rows] == ["AUD-2", "AUD-3", "AUD-6"]


def test_export_json_by_audit_ids(cli, seeded, rec, tmp_path, monkeypatch):
    sample_logs()
    monkeypatch.chdir(tmp_path)
    _, out = cli(*AUDITOR, "8", "", "", "", "", "", "AUD-4, AUD-5", "json", "exports/picked.json", "0", "x")
    data = json.loads((tmp_path / "exports" / "picked.json").read_text())
    rec("terminal/auditor.py::AuditorMenu.export", "audit IDs AUD-4, AUD-5, json", "2 records", len(data))
    assert sorted(d["audit_id"] for d in data) == ["AUD-4", "AUD-5"]
    assert "Exported 2 record(s)" in out


def test_export_no_results(cli, seeded, rec, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _, out = cli(*AUDITOR, "8", "", "NOPE", "", "", "", "", "0", "x")
    rec("terminal/auditor.py::AuditorMenu.export", "action NOPE", "nothing exported", "nothing" in out)
    assert "No results: no audit entries match, so nothing was exported." in out
    assert not (tmp_path / "exports").exists()


def test_consistency_check(cli, seeded, rec):
    """#37"""
    _, clean = cli(*AUDITOR, "9", "0", "x")
    put("hardware_assets", "HW-1", {"asset_id": "HW-1", "title": "Dell", "status": "Available"})
    put("asset_assignments", "ASG-1", {"assignment_id": "ASG-1", "asset_id": "HW-1", "employee_id": "E001",
                                       "assignment_date": "2026-12-05", "status": "Active",
                                       "assigned_by": "2"})
    _, out = cli(*AUDITOR, "9", "0", "x")
    rec("terminal/auditor.py::AuditorMenu.consistency", "clean data; Available asset with active assignment",
        "no issues; mismatch listed", "ACTIVE_ASSIGNMENT_STATUS_MISMATCH" in out)
    assert "No consistency issues found in the asset records." in clean
    assert "ACTIVE_ASSIGNMENT_STATUS_MISMATCH" in out
    assert "Asset is marked Available but has an active assignment (ASG-1)" in out


def test_auditor_menu_is_read_only(cli, seeded, rec):
    """Using every Auditor option doesn't change assets, assignments or earlier audit entries."""
    sample_logs()
    put("hardware_assets", "HW-1", {"asset_id": "HW-1", "title": "Dell", "status": "Available"})
    before = copy.deepcopy(db_json.DB)
    cli(*AUDITOR, "1", "", "", "2", "", "", "", "", "", "3", "HW-1", "4", "", "5", "",
        "6", "HW-1", "7", "", "", "", "", "", "", "n", "9", "0", "x")
    after = db_json.DB
    new_events = [e for k, e in after["audit_logs"].items() if k not in before["audit_logs"]]
    unchanged = all(after[k] == before[k] for k in before if k != "audit_logs") and \
        all(after["audit_logs"][k] == v for k, v in before["audit_logs"].items())
    rec("terminal/auditor.py::AuditorMenu", "every option", "only login events added",
        (unchanged, sorted(e["event_type"] for e in new_events)))
    assert unchanged
    assert {e["event_type"] for e in new_events} <= {"LOGIN_SUCCEEDED"}
