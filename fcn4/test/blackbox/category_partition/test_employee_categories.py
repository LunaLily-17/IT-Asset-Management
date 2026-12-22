"""Category partitioning for incident, condition, urgency and request types."""
import pytest
from services import employee_service as s

@pytest.mark.parametrize("urgency", ["Low", "Normal", "High", "Urgent"])
def test_each_supported_urgency_category(employee_db, assigned_asset, urgency):
    assert s.submit_support_request("E001", assigned_asset, "Issue", urgency)["details"]["urgency"] == urgency

@pytest.mark.parametrize("incident", ["Lost", "Stolen"])
def test_each_incident_category(employee_db, assigned_asset, incident):
    assert s.report_lost_or_stolen_asset("E001", assigned_asset, incident, "Incident")["details"]["incident_type"] == incident

@pytest.mark.parametrize("condition", ["Good", "Fair", "Poor", "Damaged"])
def test_each_condition_category(employee_db, assigned_asset, condition):
    assert s.submit_condition_feedback("E001", assigned_asset, condition, 3, "Observed")["condition"] == condition

def test_unknown_category_rejected(employee_db, assigned_asset):
    with pytest.raises(ValueError): s.submit_support_request("E001", assigned_asset, "Issue", "Critical")
