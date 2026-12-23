"""Mutation-oriented tests: assertions designed to kill common guard mutations."""
import pytest
from services import employee_service as s

def test_rating_lower_and_upper_guard_mutants_are_detected(employee_db, assigned_asset):
    for bad in (0,6):
        with pytest.raises(ValueError): s.submit_condition_feedback("E001", assigned_asset, "Good", bad, "Test")

def test_ownership_guard_mutant_is_detected(employee_db, assigned_asset):
    with pytest.raises(s.EmployeeAssetNotAssigned): s.submit_support_request("E002", assigned_asset, "Not owner")

def test_closed_request_guard_mutant_is_detected(employee_db, assigned_asset):
    r=s.submit_support_request("E001", assigned_asset, "Issue")
    s.update_employee_request(r["request_id"], "Rejected", "No", "M1")
    with pytest.raises(s.EmployeeRequestConflict): s.update_employee_request(r["request_id"], "Approved", "Try", "M1")
