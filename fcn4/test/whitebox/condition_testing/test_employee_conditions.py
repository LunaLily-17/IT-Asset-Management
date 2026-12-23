"""Condition testing: independently vary compound input and state predicates."""
from datetime import date
import pytest
from services import employee_service as s

@pytest.mark.parametrize("employee_id,asset_id,valid", [("E001","HW-100",True),("E002","HW-100",False),("E001","",False),("", "HW-100",False)])
def test_employee_asset_guard_conditions(employee_db, assigned_asset, employee_id, asset_id, valid):
    if valid: assert s.get_my_asset_details(employee_id, asset_id)["asset_id"] == asset_id
    else:
        with pytest.raises((ValueError,s.EmployeeAssetNotAssigned)): s.get_my_asset_details(employee_id, asset_id)

def test_independent_loan_date_type_and_order_conditions(employee_db):
    with pytest.raises(ValueError): s.request_temporary_loan("E001", "Laptop", "Work", "2027-01-01", date(2027,1,2))
    with pytest.raises(ValueError): s.request_temporary_loan("E001", "Laptop", "Work", date(2027,1,2), date(2027,1,1))
    assert s.request_temporary_loan("E001", "Laptop", "Work", date(2027,1,1), date(2027,1,2))["status"] == "Submitted"
