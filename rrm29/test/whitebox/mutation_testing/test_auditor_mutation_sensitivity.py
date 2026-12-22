"""Mutation-oriented tests: assertions designed to kill common guard and comparison changes."""
from datetime import date

import pytest

from database import db_json
from services import auditor_service as auditor


def put(collection, key, record):
    with db_json.DB_LOCK:
        db_json.DB[collection][key] = record
        db_json.save_db()


def test_reversed_date_guard_mutant_is_detected(seeded):
    # Changing "date_to < date_from" to "<=" would wrongly reject equal dates.
    auditor.check_date_range(date(2026, 12, 5), date(2026, 12, 5))
    with pytest.raises(ValueError):
        auditor.check_date_range(date(2026, 12, 5), date(2026, 12, 4))


def test_date_boundary_mutants_are_detected(seeded):
    # Changing "<" to "<=" or ">" to ">=" on the range ends would drop the boundary days.
    for audit_id, stamp in [("AUD-1", "2026-12-05T00:00:00+00:00"),
                            ("AUD-2", "2026-12-07T23:00:00+00:00")]:
        put("audit_logs", audit_id, {"audit_id": audit_id, "event_type": "LOGIN_SUCCEEDED",
                                     "performed_by": "2", "timestamp": stamp})
    found = auditor.search_logs(date_from=date(2026, 12, 5), date_to=date(2026, 12, 7))
    assert sorted(e["audit_id"] for e in found) == ["AUD-1", "AUD-2"]


def test_newest_first_sort_mutant_is_detected(seeded):
    for audit_id, day in [("AUD-1", "01"), ("AUD-2", "02")]:
        put("audit_logs", audit_id, {"audit_id": audit_id, "event_type": "LOGIN_SUCCEEDED",
                                     "performed_by": "2", "timestamp": f"2026-12-{day}T08:00:00+00:00"})
    assert [e["audit_id"] for e in auditor.all_entries()] == ["AUD-2", "AUD-1"]
    assert [e["audit_id"] for e in auditor.all_entries(newest_first=False)] == ["AUD-1", "AUD-2"]


def test_sensitive_field_hiding_mutant_is_detected(seeded):
    shown = auditor.entry_details({"audit_id": "AUD-S", "password_hash": "abc", "api_token": "t"})
    assert shown["password_hash"] == "(hidden)"
    assert shown["api_token"] == "(hidden)"


def test_status_mismatch_guard_mutant_is_detected(seeded):
    put("hardware_assets", "HW-1", {"asset_id": "HW-1", "title": "Dell", "status": "Available",
                                    "assigned_employee_id": "E001"})
    put("asset_assignments", "ASG-1", {"assignment_id": "ASG-1", "asset_id": "HW-1",
                                       "employee_id": "E001", "status": "Active",
                                       "assignment_date": "2026-12-01"})
    assert [i["type"] for i in auditor.check_consistency()] == ["ACTIVE_ASSIGNMENT_STATUS_MISMATCH"]
