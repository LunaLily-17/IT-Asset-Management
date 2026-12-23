"""Z3 symbolic path-condition models for Auditor date-range, filter and consistency decisions.
These tests model predicates in the source; they do not claim an automatic executor.
"""
from datetime import date

import pytest

z3 = pytest.importorskip("z3", reason="Install z3-solver to run symbolic/concolic tests")
Int, Bool, Solver, sat, unsat = z3.Int, z3.Bool, z3.Solver, z3.sat, z3.unsat

from database import db_json
from services import auditor_service as auditor


def test_symbolic_date_range_path_conditions():
    # Days are counted from 1 Dec 2026. Rejected path: to_day < from_day.
    start, end = Int("from_day"), Int("to_day")
    accepted = Solver(); accepted.add(end >= start, start == 5, end == 5); assert accepted.check() == sat
    rejected = Solver(); rejected.add(end < start, start == 5, end == 4); assert rejected.check() == sat
    both = Solver(); both.add(end >= start, end < start); assert both.check() == unsat

    auditor.check_date_range(date(2026, 12, 5), date(2026, 12, 5))
    with pytest.raises(ValueError):
        auditor.check_date_range(date(2026, 12, 5), date(2026, 12, 4))


def test_symbolic_date_filter_path_conditions(seeded):
    # An entry on "day" is kept when (no from or day >= from) and (no to or day <= to).
    day, start, end = Int("day"), Int("from_day"), Int("to_day")
    inside = Solver(); inside.add(day >= start, day <= end, start == 5, end == 7, day == 7)
    assert inside.check() == sat
    after = Solver(); after.add(day > end, end == 7, day == 8); assert after.check() == sat

    with db_json.DB_LOCK:
        for audit_id, d in [("AUD-7", "07"), ("AUD-8", "08")]:
            db_json.DB["audit_logs"][audit_id] = {"audit_id": audit_id, "event_type": "LOGIN_SUCCEEDED",
                                                  "performed_by": "2",
                                                  "timestamp": f"2026-12-{d}T08:00:00+00:00"}
        db_json.save_db()
    found = auditor.search_logs(date_from=date(2026, 12, 5), date_to=date(2026, 12, 7))
    assert [e["audit_id"] for e in found] == ["AUD-7"]


def test_symbolic_consistency_status_path_conditions(seeded):
    # Mismatch path: the asset has an active assignment AND its status is not "Assigned".
    has_active, assigned = Bool("has_active"), Bool("status_assigned")
    mismatch = Solver(); mismatch.add(has_active, z3.Not(assigned)); assert mismatch.check() == sat
    fine = Solver(); fine.add(has_active, assigned, z3.Not(assigned)); assert fine.check() == unsat

    with db_json.DB_LOCK:
        db_json.DB["hardware_assets"]["HW-1"] = {"asset_id": "HW-1", "title": "Dell",
                                                 "status": "Available", "assigned_employee_id": "E001"}
        db_json.DB["asset_assignments"]["ASG-1"] = {"assignment_id": "ASG-1", "asset_id": "HW-1",
                                                    "employee_id": "E001", "status": "Active",
                                                    "assignment_date": "2026-12-01"}
        db_json.save_db()
    assert [i["type"] for i in auditor.check_consistency()] == ["ACTIVE_ASSIGNMENT_STATUS_MISMATCH"]
