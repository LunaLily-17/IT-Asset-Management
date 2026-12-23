"""Observe the day before, on and after the custody and due-date limits."""

from datetime import timedelta
import pytest
from wkpk1.test.custody import (
    ACTOR,
    START,
    assign,
    check_holder,
    db,
    inventory,
    life,
    transfer,
    unchanged,
)


@pytest.mark.parametrize("operation", ["return", "transfer", "due"])
@pytest.mark.parametrize("delta", [-1, 0, 1])
def test_custody_dates(inventory, operation, delta):
    key = inventory["Software"]
    old = assign(key)["assignment_id"]
    edge = START + timedelta(days=delta)
    when = START if operation == "due" else edge

    def submit():
        if operation == "return":
            return life.record_return(key, when, "Fair", None, ACTOR)
        return transfer(key, when=when, due=edge if operation == "due" else None)

    if delta < 0:
        with unchanged(ValueError):
            submit()
        return
    result = submit()
    if operation == "return":
        check_holder(key, None, "ASSET_RETURNED")
        assert result["status"] == "Returned"
    else:
        check_holder(key, "E2", "ASSET_TRANSFERRED")
        assert result["new_assignment"]["assignment_date"] == when.isoformat()
        assert result["new_assignment"]["due_date"] == (
            edge.isoformat() if operation == "due" else None
        )
    assert db.DB["asset_assignments"][old]["return_date"] == when.isoformat()


@pytest.mark.parametrize(
    "choice,expected", [("0", "Good"), ("1", "Good"), ("4", "Damaged"), ("5", "Damaged")]
)
def test_condition_choice_limits(inventory, choice, expected):
    # Only choices outside 1–4 should consume the retry supplied by name.
    from wkpk1.test.custody import menu_session

    key = inventory["Software"]
    old = assign(key)["assignment_id"]
    outside = choice in ("0", "5")
    retry = [expected] if outside else []
    text = menu_session(["3", key, "", choice, *retry, "receipt"])
    assert ("Choose a number" in text) == outside
    check_holder(key, None, "ASSET_RETURNED")
    assert db.DB["asset_assignments"][old]["condition_on_return"] == expected
