"""Statement-oriented tests for each Employee service operation."""
from datetime import date
from services import employee_service as s

def test_read_and_detail_statements(employee_db, assigned_asset):
    assert len(s.get_my_assigned_assets("E001")) == 1
    assert s.get_my_asset_details("E001", assigned_asset)["title"] == "Test Laptop"

def test_all_request_creation_statements(employee_db, assigned_asset):
    assert s.submit_support_request("E001", assigned_asset, "Issue")["request_type"] == "Support"
    assert s.submit_replacement_request("E001", assigned_asset, "Repeated fault")["request_type"] == "Replacement"
    assert s.report_lost_or_stolen_asset("E001", assigned_asset, "Lost", "Missing")["request_type"] == "Lost or Stolen"
    assert s.request_temporary_loan("E001", "Monitor", "Remote work", date(2027,1,1), date(2027,1,2))["request_type"] == "Temporary Loan"
    assert s.request_asset_return("E001", assigned_asset, "Good")["request_type"] == "Return"

def test_acknowledgement_feedback_and_queries(employee_db, assigned_asset):
    assert s.acknowledge_asset_receipt("E001", assigned_asset, "Good")["asset_id"] == assigned_asset
    assert s.submit_condition_feedback("E001", assigned_asset, "Fair", 4, "Battery")["rating"] == 4
    assert len(s.get_my_requests("E001")) == 0
    assert s.list_employee_requests() == []
