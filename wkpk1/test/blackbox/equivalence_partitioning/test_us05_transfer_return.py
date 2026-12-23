"""Custody classes after a transfer: previous, current and released holders."""

import pytest
from wkpk1.test.custody import (
    ACTOR,
    START,
    assets,
    assign,
    check_holder,
    db,
    inventory,
    life,
    transfer,
    unchanged,
)


@pytest.mark.parametrize("category", ["Hardware", "Software"])
def test_return_after_transfer(inventory, category):
    key = inventory[category]
    original = assign(key)
    moved = transfer(key)
    receipt = life.record_return(key, START, "Poor", "repair", ACTOR)
    event = check_holder(key, None, "ASSET_RETURNED")
    assert event["employee_id"] == "E2"
    assert receipt["assignment_id"] == moved["new_assignment"]["assignment_id"]
    assert db.DB["asset_assignments"][original["assignment_id"]]["status"] == "Transferred"
    assert assets.get_asset(key)["status"] == "Under Maintenance"
    with unchanged(assets.AssetAssignmentNotFound):
        transfer(key)


@pytest.mark.parametrize("target", ["", "   "])
def test_empty_recipient(inventory, target):
    key = inventory["Hardware"]
    assign(key)
    with unchanged(ValueError):
        transfer(key, target)


@pytest.mark.parametrize(
    "condition,expected", [("Good", "Available"), ("Damaged", "Under Maintenance")]
)
def test_terminal_return_classes(inventory, condition, expected):
    # Good and Damaged represent reusable and repair-required returns. Both end custody.
    from wkpk1.test.custody import menu_session

    key = inventory["Hardware"]
    assign(key)
    text = menu_session(["3", "1", str(START), condition, "receipt", "3"])
    assert "no assets" in text and expected in text
    check_holder(key, None, "ASSET_RETURNED")
    assert assets.get_asset(key)["status"] == expected
