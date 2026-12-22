"""Statement-oriented tests that run each Auditor service operation once."""
from datetime import date

import pytest

from database import db_json
from services import auditor_service as auditor


def put(collection, key, record):
    with db_json.DB_LOCK:
        db_json.DB[collection][key] = record
        db_json.save_db()


@pytest.fixture
def logs(seeded):
    put("hardware_assets", "HW-1", {"asset_id": "HW-1", "title": "Dell", "status": "Assigned",
                                    "assigned_employee_id": "E001"})
    put("asset_assignments", "ASG-1", {"assignment_id": "ASG-1", "asset_id": "HW-1",
                                       "employee_id": "E001", "assignment_date": "2026-12-05",
                                       "status": "Active", "assigned_by": "2"})
    for audit_id, event, day, details in [
        ("AUD-1", "LOGIN_SUCCEEDED", "01", {}),
        ("AUD-2", "ASSET_REGISTERED", "02", {"asset_id": "HW-1"}),
        ("AUD-3", "ASSET_ASSIGNED", "05", {"asset_id": "HW-1", "employee_id": "E001",
                                           "assignment_id": "ASG-1"}),
        ("AUD-4", "USER_CREATED", "07", {"target_user_id": 6, "role": "Employee"}),
    ]:
        put("audit_logs", audit_id, dict(audit_id=audit_id, event_type=event, performed_by="2",
                                         timestamp=f"2026-12-{day}T08:00:00+00:00", **details))
    return seeded


def test_view_find_and_display_statements(logs):
    assert [e["audit_id"] for e in auditor.all_entries()] == ["AUD-4", "AUD-3", "AUD-2", "AUD-1"]
    assert auditor.view_logs(limit=2)[1] == 4
    assert auditor.find_entry("aud-3")["event_type"] == "ASSET_ASSIGNED"
    assert auditor.display_rows(auditor.view_logs()[0])[0]["user"] == "2 (win)"
    assert auditor.entry_details(auditor.find_entry("AUD-3"))["asset_id"] == "HW-1"


def test_search_and_describe_statements(logs):
    assert len(auditor.search_logs(action="ASSET")) == 2
    assert auditor.describe_filters(user="win", date_from=date(2026, 12, 1)) == [
        "user = win", "period = 2026-12-01 to today"]


def test_review_statements(logs):
    assert auditor.asset_changes("HW-1")["changes"]
    assert [r["action"] for r in auditor.account_activity()] == ["USER_CREATED"]
    assert auditor.incomplete_entries() == []
    assert auditor.custody_trail("HW-1")["assignments"][0]["assignment_id"] == "ASG-1"
    assert auditor.check_consistency() == []


def test_report_export_and_save_statements(logs, tmp_path):
    report = auditor.generate_report("5", action="ASSET")
    assert report["total_entries"] == 2
    assert report["generated_by"] == "5 (rohit)"
    assert "Audit Report" in auditor.report_text(report)
    text = auditor.export_records(report["entries"], "json")
    saved = auditor.save_text(tmp_path / "exports" / "audit.json", text)
    assert saved.read_text() == text
