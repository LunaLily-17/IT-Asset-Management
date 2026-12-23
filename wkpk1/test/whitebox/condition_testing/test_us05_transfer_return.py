"""Test optional date guards and the order of recipient checks."""

from datetime import timedelta
import pytest
from wkpk1.test.custody import (
    START,
    assets,
    assign,
    check_holder,
    db,
    inventory,
    transfer,
    unchanged,
)


@pytest.mark.parametrize(
    "when,due,accepted",
    [
        (None, None, True),
        (None, START, False),
        (START, None, True),
        (START, START - timedelta(days=1), False),
        (START, START, True),
    ],
)
def test_due_and_transfer_present(inventory, when, due, accepted):
    # Vary date presence separately from ordering. Equal dates satisfy the ordering check.
    key = inventory["Hardware"]
    assign(key)
    if accepted:
        transfer(key, when=when, due=due)
        check_holder(key, "E2", "ASSET_TRANSFERRED")
    else:
        with unchanged(ValueError):
            transfer(key, when=when, due=due)


def test_same_holder_precedes_directory_check(inventory):
    key = inventory["Hardware"]
    assign(key)
    del db.DB["employees"]["E1"]
    db.save_db()
    with unchanged(assets.AssetAssignmentConflict):
        transfer(key, "E1")
    with unchanged(assets.EmployeeNotFound):
        transfer(key, "absent")
    with unchanged(assets.EmployeeNotEligible):
        transfer(key, "E3")
    transfer(key)
    check_holder(key, "E2", "ASSET_TRANSFERRED")


@pytest.mark.parametrize("actor", [None, "", "  "])
def test_actor_guard_precedes_custody_lookup(inventory, actor):
    from wkpk1.test.custody import life

    key = inventory["Missing"]
    with unchanged(PermissionError):
        transfer(key, actor=actor)
    with unchanged(PermissionError):
        life.record_return(key, START, "Good", None, actor)


def test_optional_transfer_and_return_prompts(inventory):
    from wkpk1.test.custody import menu_session

    key = inventory["Software"]
    assign(key)
    text = menu_session(["4", key, "E2", "", "", "", "", "3", key, "", "", "Fair", ""])
    assert "This field is required" in text
    check_holder(key, None, "ASSET_RETURNED")
    rows = list(db.DB["asset_assignments"].values())
    assert [row["status"] for row in rows] == ["Transferred", "Returned"]
    assert rows[0]["return_date"] == rows[1]["assignment_date"]
    assert rows[1]["due_date"] is None and rows[1]["return_notes"] is None
