"""Adjacent due dates and inclusive field lengths on a leap day."""

from datetime import timedelta
import pytest
from pydantic import ValidationError
from wkpk1.test.custody import START, assign, assets, check_holder, inventory, unchanged


@pytest.mark.parametrize("delta", [-1, 0, 1])
def test_due_relative_to_assignment(inventory, delta):
    key = inventory["Software"]
    due = START + timedelta(days=delta)
    if delta < 0:
        with unchanged(ValidationError):
            assign(key, due=due)
    else:
        assign(key, due=due)
        check_holder(key, "E1", "ASSET_ASSIGNED")
        assert assets.get_current_asset_assignment(key)["due_date"] == due.isoformat()


@pytest.mark.parametrize("field,limit", [("notes", 2000), ("condition_at_handover", 500)])
@pytest.mark.parametrize("delta", [-1, 0, 1])
def test_text_limit(inventory, field, limit, delta):
    key = inventory["Hardware"]
    value = "a" * (limit + delta)
    if delta == 1:
        with unchanged(ValidationError):
            assign(key, **{field: value})
    else:
        assign(key, **{field: value})
        check_holder(key, "E1", "ASSET_ASSIGNED")
        assert assets.get_current_asset_assignment(key)[field] == value


@pytest.mark.parametrize(
    "row,category", [("0", "Hardware"), ("1", "Hardware"), ("2", "Software"), ("3", "Software")]
)
def test_first_and_last_asset_row(inventory, row, category):
    # Rows 1 and 2 select directly. Only their outside neighbours should consume a retry.
    from wkpk1.test.custody import menu_session

    outside = row in ("0", "3")
    retry = [inventory[category]] if outside else []
    output = menu_session(["1", row, *retry, "E1", "today", "", "", "", "2", inventory[category]])
    assert ("Enter a row number" in output) == outside
    check_holder(inventory[category], "E1", "ASSET_ASSIGNED")
