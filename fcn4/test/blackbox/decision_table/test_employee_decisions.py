"""Decision-table tests: ownership, account status and request lifecycle."""
import pytest
from services import employee_service as s

def test_active_owner_can_submit(employee_db, assigned_asset):
    assert s.submit_support_request("E001", assigned_asset, "Issue")["status"] == "Submitted"

def test_non_owner_cannot_submit_for_asset(employee_db, assigned_asset):
    with pytest.raises(s.EmployeeAssetNotAssigned): s.submit_support_request("E002", assigned_asset, "Issue")

def test_inactive_employee_cannot_submit(employee_db, assigned_asset):
    with pytest.raises(s.EmployeeAssetNotAssigned): s.submit_support_request("E003", assigned_asset, "Issue")

def test_closed_request_cannot_be_reopened(employee_db, assigned_asset):
    req=s.submit_support_request("E001", assigned_asset, "Issue")
    s.update_employee_request(req["request_id"], "Rejected", "Not approved", "M001")
    with pytest.raises(s.EmployeeRequestConflict): s.update_employee_request(req["request_id"], "In Progress", "Retry", "M001")
