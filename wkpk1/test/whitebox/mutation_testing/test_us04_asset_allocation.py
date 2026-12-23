"""Kill changes to availability, active-record matching and employee guards."""

from datetime import timedelta
import pytest
from wkpk1.test.custody import START, assets, assign, check_holder, db, inventory, unchanged


def test_ignore_foreign_active_and_same_asset_closed(inventory):
    key = inventory["Hardware"]
    assign(inventory["Software"])
    db.DB["asset_assignments"]["closed"] = {"asset_id": key, "status": "Returned"}
    db.save_db()
    assert assets.find_active_assignment(key) is None
    with unchanged(assets.AssetAssignmentNotFound):
        assets.get_current_asset_assignment(key)
    row = assign(key, due=START)
    event = check_holder(key, "E1", "ASSET_ASSIGNED")
    assert event["assignment_id"] == row["assignment_id"]


@pytest.mark.parametrize("field,value", [("status", "Assigned"), ("assigned_employee_id", "E2")])
def test_one_conflict_suffices(inventory, field, value):
    # A single blocker must reject the loan. Replacing OR with AND would let it through.
    key = inventory["Hardware"]
    assets.find_assignment_asset(key)[field] = value
    db.save_db()
    with unchanged(assets.AssetAssignmentConflict):
        assign(key)


def test_employee_and_actor_precedence(inventory):
    key = inventory["Software"]
    with unchanged(PermissionError):
        assign("missing", actor=" ")
    with unchanged(assets.AssetAssignmentNotFound):
        assign("missing")
    with unchanged(assets.EmployeeNotFound):
        assign(key, "absent")
    with unchanged(assets.EmployeeNotEligible):
        assign(key, "E3")
    assign(key, due=START + timedelta(days=1))
    check_holder(key, "E1", "ASSET_ASSIGNED")
