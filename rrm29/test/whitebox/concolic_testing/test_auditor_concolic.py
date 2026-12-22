"""Concolic-style tests: concrete execution followed by solver-guided path flips.
The concrete calls exercise the implementation; Z3 solves alternate path constraints.
"""
from datetime import date, timedelta

import pytest

z3 = pytest.importorskip("z3", reason="Install z3-solver to run symbolic/concolic tests")
Int, Solver, sat = z3.Int, z3.Solver, z3.sat

from database import db_json
from services import auditor_service as auditor

BASE = date(2026, 12, 1)


def day_number(value):
    return (value - BASE).days


def test_concolic_date_range_concrete_then_flip():
    # Concrete run: 5 Dec to 7 Dec is accepted.
    auditor.check_date_range(date(2026, 12, 5), date(2026, 12, 7))

    # Negate the accepted path (to >= from) and let Z3 pick a "to" day.
    start, end = Int("from_day"), Int("to_day")
    solver = Solver()
    solver.add(start == day_number(date(2026, 12, 5)), end < start)
    assert solver.check() == sat
    flipped_end = BASE + timedelta(days=solver.model()[end].as_long())
    with pytest.raises(ValueError):
        auditor.check_date_range(date(2026, 12, 5), flipped_end)


def test_concolic_asset_filter_concrete_then_flip(seeded):
    with db_json.DB_LOCK:
        db_json.DB["audit_logs"]["AUD-1"] = {"audit_id": "AUD-1", "event_type": "ASSET_REGISTERED",
                                             "performed_by": "2", "asset_id": "HW-1",
                                             "timestamp": "2026-12-02T08:00:00+00:00"}
        db_json.save_db()
    # Concrete run: filtering by HW-1 finds the entry.
    assert [e["audit_id"] for e in auditor.search_logs(asset="HW-1")] == ["AUD-1"]

    # Flip to the "asset does not match" path: choose an asset number other than 1.
    asset_no = Int("asset_number")
    solver = Solver()
    solver.add(asset_no != 1, asset_no > 1, asset_no < 100)
    assert solver.check() == sat
    other = f"HW-{solver.model()[asset_no].as_long()}"
    assert auditor.search_logs(asset=other) == []


def test_concolic_consistency_concrete_then_flip(seeded):
    def store(status):
        with db_json.DB_LOCK:
            db_json.DB["hardware_assets"]["HW-1"] = {"asset_id": "HW-1", "title": "Dell",
                                                     "status": status, "assigned_employee_id": "E001"}
            db_json.DB["asset_assignments"]["ASG-1"] = {"assignment_id": "ASG-1", "asset_id": "HW-1",
                                                        "employee_id": "E001", "status": "Active",
                                                        "assignment_date": "2026-12-01"}
            db_json.save_db()

    # Concrete run: Assigned with an active assignment is consistent.
    store("Assigned")
    assert auditor.check_consistency() == []

    # Flip the status condition: status code 0 means Assigned, any other code does not.
    status_code = Int("status_code")
    solver = Solver()
    solver.add(status_code != 0, status_code >= 0)
    assert solver.check() == sat
    statuses = {1: "Available", 2: "Under Maintenance", 3: "Retired"}
    store(statuses.get(solver.model()[status_code].as_long(), "Available"))
    assert "ACTIVE_ASSIGNMENT_STATUS_MISMATCH" in [i["type"] for i in auditor.check_consistency()]
