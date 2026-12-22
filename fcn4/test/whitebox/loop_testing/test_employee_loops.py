"""Loop testing for assignment lookup, duplicate detection and request filtering."""
import pytest
from database import db_json
from services import employee_service as s

def test_assignment_lookup_zero_one_many_iterations(employee_db, assigned_asset):
    assert s.get_my_assigned_assets("E002") == []
    for n in range(2):
        aid=f"HW-{200+n}"; db_json.DB["hardware_assets"][aid]={"asset_id":aid,"title":aid,"status":"Assigned"}
        db_json.DB["asset_assignments"][f"ASG-{n}"]={"assignment_id":f"ASG-{n}","asset_id":aid,"employee_id":"E001","assignment_date":"2026-12-02","status":"Active"}
    assert len(s.get_my_assigned_assets("E001")) == 3
    assert s.get_my_asset_details("E001", "HW-201")["asset_id"] == "HW-201"

def test_request_filter_loop_zero_one_many(employee_db, assigned_asset):
    assert s.get_my_requests("E001") == []
    s.submit_support_request("E001", assigned_asset, "one")
    assert len(s.get_my_requests("E001")) == 1
    s.submit_replacement_request("E001", assigned_asset, "two")
    assert len(s.get_my_requests("E001")) == 2
    assert len(s.list_employee_requests()) == 2

def test_acknowledgement_duplicate_scan_loop(employee_db, assigned_asset):
    s.acknowledge_asset_receipt("E001", assigned_asset, "Good")
    with pytest.raises(s.EmployeeRequestConflict): s.acknowledge_asset_receipt("E001", assigned_asset, "Fair")
