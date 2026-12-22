"""Decision-table tests: asset status, active assignment and holder combinations."""
from datetime import date

import pytest

from database import db_json
from services import auditor_service as auditor


def put(collection, key, record):
    with db_json.DB_LOCK:
        db_json.DB[collection][key] = record
        db_json.save_db()


def asset(asset_id, status, holder=None):
    put("hardware_assets", asset_id, {"asset_id": asset_id, "title": "Laptop",
                                      "status": status, "assigned_employee_id": holder})


def active_assignment(assignment_id, asset_id, employee_id="E001"):
    put("asset_assignments", assignment_id, {
        "assignment_id": assignment_id, "asset_id": asset_id, "employee_id": employee_id,
        "assignment_date": "2026-12-01", "status": "Active", "assigned_by": "2",
    })


def issues_for(asset_id):
    return sorted(i["type"] for i in auditor.check_consistency() if i["record_id"] == asset_id)


# status, active assignment, holder, expected issues
@pytest.mark.parametrize("status, assigned, holder, expected", [
    ("Assigned", True, "E001", []),
    ("Available", False, None, []),
    ("Available", True, "E001", ["ACTIVE_ASSIGNMENT_STATUS_MISMATCH"]),
    ("Assigned", False, None, ["ASSIGNED_WITHOUT_ASSIGNMENT"]),
    ("Assigned", True, "E002", ["HOLDER_MISMATCH"]),
])
def test_consistency_decision_table(seeded, status, assigned, holder, expected):
    asset("HW-1", status, holder)
    if assigned:
        active_assignment("ASG-1", "HW-1")
    assert issues_for("HW-1") == expected


def test_two_active_assignments_rule(seeded):
    asset("HW-1", "Assigned", "E001")
    active_assignment("ASG-1", "HW-1")
    active_assignment("ASG-2", "HW-1", "E002")
    assert "MULTIPLE_ACTIVE_ASSIGNMENTS" in issues_for("HW-1")


def test_date_range_decision_table():
    d5, d7 = date(2026, 12, 5), date(2026, 12, 7)
    # No dates, only a "from" date, and "from" before "to" are all accepted.
    for start, end in [(None, None), (d5, None), (d5, d7)]:
        assert auditor.check_date_range(start, end) is None
    # "from" after "to" is rejected.
    with pytest.raises(ValueError):
        auditor.check_date_range(d7, d5)
