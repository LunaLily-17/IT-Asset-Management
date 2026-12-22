"""Equivalence partitioning: valid/invalid employee, asset and request inputs."""
import pytest
from services import employee_service as s

def test_employee_id_valid_partition(employee_db, assigned_asset):
    assert s.get_my_assigned_assets(" E001 ")[0]["asset"]["asset_id"] == "HW-100"

@pytest.mark.parametrize("employee_id", [None, "", "   ", 12])
def test_employee_id_invalid_partition(employee_db, employee_id):
    with pytest.raises(ValueError, match="Employee ID"):
        s.get_my_assigned_assets(employee_id)

def test_assigned_and_unassigned_asset_partitions(employee_db, assigned_asset):
    assert s.get_my_asset_details("E001", assigned_asset)["asset_id"] == assigned_asset
    with pytest.raises(s.EmployeeAssetNotAssigned):
        s.get_my_asset_details("E002", assigned_asset)

def test_active_and_inactive_employee_partitions(employee_db, assigned_asset):
    s.submit_support_request("E001", assigned_asset, "Screen issue")
    with pytest.raises(s.EmployeeAssetNotAssigned):
        s.submit_support_request("E003", assigned_asset, "Screen issue")

def test_request_status_partitions(employee_db, assigned_asset):
    req=s.submit_support_request("E001", assigned_asset, "Keyboard issue")
    assert s.update_employee_request(req["request_id"], "In Progress", "Assigned", "M001")["status"] == "In Progress"
    with pytest.raises(ValueError): s.update_employee_request(req["request_id"], "Submitted", "", "M001")
