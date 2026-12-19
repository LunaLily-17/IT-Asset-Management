"""Lab 8: recipient constraints apply to transfers only."""

from datetime import timedelta
import pytest
from wkpk1.test.custody import menu_session
from wkpk1.test.custody import (
    ACTOR,
    START,
    assets,
    assign,
    check_holder,
    db,
    frames,
    inventory,
    life,
    unchanged,
)


@pytest.mark.parametrize("frame", frames(6, "custody"))
def test_custody(frame, inventory):
    key = inventory["Hardware"]
    old = assign(key)["assignment_id"]
    when = START + timedelta(days=int(frame["Date"] == "Later"))
    recipient = frame["Recipient"]
    if frame["Action"] == "Return":
        assert recipient == "None"
        text = menu_session(["3", key, str(when), frame["Condition"], ""])
        assert "Return recorded" in text
        check_holder(key, None, "ASSET_RETURNED")
        expected = {"Good": "Available", "Poor": "Under Maintenance"}[frame["Condition"]]
        assert assets.get_asset(key)["status"] == expected
    else:
        target = {"Same": "E1", "Inactive": "E3", "Unknown": "E9", "Active": "E2"}[recipient]
        errors = {
            "E1": assets.AssetAssignmentConflict,
            "E3": assets.EmployeeNotEligible,
            "E9": assets.EmployeeNotFound,
        }
        request = life.AssetTransferRequest(
            to_employee_id=target, transfer_date=when, condition_at_handover=frame["Condition"]
        )
        if target in errors:
            with unchanged(errors[target]):
                life.transfer_asset(key, request, ACTOR)
            return
        text = menu_session(["4", key, target, str(when), "", frame["Condition"], ""])
        assert "Transferred" in text
        check_holder(key, target, "ASSET_TRANSFERRED")
    closed = db.DB["asset_assignments"][old]
    assert closed["return_date"] == when.isoformat()
    assert closed["condition_on_return"] == frame["Condition"]
