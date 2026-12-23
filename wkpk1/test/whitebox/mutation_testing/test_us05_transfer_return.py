"""Distinguish inverted recipient checks, date comparisons and return mapping."""

from datetime import timedelta
import pytest
from wkpk1.test.custody import (
    ACTOR,
    START,
    assets,
    assign,
    check_holder,
    inventory,
    life,
    transfer,
    unchanged,
)


@pytest.mark.parametrize("condition,status", [("Fair", "Available"), ("Poor", "Under Maintenance")])
def test_date_order_and_condition_membership(inventory, condition, status):
    # Fair and Poor fall on opposite sides of the return policy, exposing inverted membership.
    key = inventory["Hardware"]
    with unchanged(life.AssetNotFound):
        life.record_return("missing", START, condition, None, ACTOR)
    with unchanged(assets.AssetAssignmentNotFound):
        transfer(key)
    assign(key)
    with unchanged(ValueError):
        life.record_return(key, START - timedelta(days=1), condition, None, ACTOR)
    life.record_return(key, START, condition, None, ACTOR)
    check_holder(key, None, "ASSET_RETURNED")
    assert assets.get_asset(key)["status"] == status
    with unchanged(assets.AssetAssignmentNotFound):
        life.record_return(key, START, condition, None, ACTOR)


def test_distinct_active_recipient_only(inventory):
    key = inventory["Software"]
    assign(key)
    for target, error in [
        ("E1", assets.AssetAssignmentConflict),
        ("E3", assets.EmployeeNotEligible),
        ("absent", assets.EmployeeNotFound),
    ]:
        with unchanged(error):
            transfer(key, target)
    transfer(key, due=START)
    check_holder(key, "E2", "ASSET_TRANSFERRED")


def test_later_due_date_is_preserved(inventory):
    """A reversed service comparison rejects a valid later due date."""
    key = inventory["Hardware"]
    assign(key)
    due = START + timedelta(days=3)
    transfer(key, due=due)
    check_holder(key, "E2", "ASSET_TRANSFERRED")
    assert assets.get_current_asset_assignment(key)["due_date"] == due.isoformat()
