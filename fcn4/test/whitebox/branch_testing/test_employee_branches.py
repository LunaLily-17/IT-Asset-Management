"""Branch testing for guards, missing records, request states and dates."""
from datetime import date
import pytest
from services import employee_service as s

def test_assignment_found_and_missing_branches(employee_db, assigned_asset):
    assert s.get_my_asset_details("E001", assigned_asset)["asset_id"] == assigned_asset
    with pytest.raises(s.EmployeeAssetNotAssigned): s.get_my_asset_details("E001", "HW-MISSING")

def test_request_status_filter_branches(employee_db, assigned_asset):
    s.submit_support_request("E001", assigned_asset, "Issue")
    assert len(s.list_employee_requests("Submitted")) == 1
    assert s.list_employee_requests("Completed") == []
    with pytest.raises(ValueError): s.list_employee_requests("Unknown")

def test_loan_date_and_optional_report_date_branches(employee_db, assigned_asset):
    assert s.report_lost_or_stolen_asset("E001", assigned_asset, "Lost", "Missing", date(2027,1,1))["details"]["reported_date"] == "2027-01-01"
    with pytest.raises(ValueError): s.report_lost_or_stolen_asset("E001", assigned_asset, "Lost", "Missing", "2027-01-01")
    with pytest.raises(ValueError): s.request_temporary_loan("E001", "Laptop", "Work", date(2027,1,2), date(2027,1,1))

def test_request_update_open_and_closed_branches(employee_db, assigned_asset):
    r=s.submit_support_request("E001", assigned_asset, "Issue")
    assert s.update_employee_request(r["request_id"], "Approved", "OK", "M1")["status"] == "Approved"
    s.update_employee_request(r["request_id"], "Completed", "Done", "M1")
    with pytest.raises(s.EmployeeRequestConflict): s.update_employee_request(r["request_id"], "Rejected", "Again", "M1")
    with pytest.raises(s.EmployeeRequestNotFound): s.update_employee_request("ERQ-NONE", "Approved", "No", "M1")
