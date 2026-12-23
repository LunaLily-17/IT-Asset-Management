"""Lab 8: replay every allocation frame against persisted inventory."""

from datetime import timedelta
import pytest
from wkpk1.test.custody import menu_session
from wkpk1.test.custody import START, assets, assign, check_holder, frames, inventory, unchanged


@pytest.mark.parametrize("frame", frames(5, "allocation"))
def test_allocation(frame, inventory):
    # Only a free asset and an eligible employee can reach handover.
    key = inventory[frame["Asset"]]
    if frame["Asset"] == "Missing":
        with unchanged(assets.AssetAssignmentNotFound):
            assign(key)
        return
    employee = {"Active": "E1", "Inactive": "E3", "Unknown": "E9"}[frame["Employee"]]
    due = START + timedelta(days=int(frame["Due"] == "Later"))
    if frame["Holder"] == "Assigned":
        assign(key, "E2")
        with unchanged(assets.AssetAssignmentConflict):
            assign(key, employee, due)
    elif employee != "E1":
        with unchanged(assets.EmployeeNotEligible if employee == "E3" else assets.EmployeeNotFound):
            assign(key, employee, due)
    else:
        text = menu_session(["1", key, employee, str(START), str(due), "", "", "2", key])
        assert "Assigned " in text and due.isoformat() in text
        check_holder(key, employee, "ASSET_ASSIGNED")
        assert assets.get_current_asset_assignment(key)["due_date"] == due.isoformat()
