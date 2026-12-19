import pytest

from database import db_json
from services import employee_service


def add_assigned_asset(employee_id="E001", asset_id="HW-EMP-1", status="Active"):
    db_json.DB["employees"][employee_id] = {
        "employee_id": employee_id,
        "full_name": "Test Employee",
        "status": "Active",
    }
    db_json.DB["hardware_assets"][asset_id] = {
        "asset_id": asset_id,
        "title": "Development Laptop",
        "category": "Hardware",
        "asset_type": "Laptop",
        "location": "Birmingham Office",
        "status": "Assigned",
        "manufacturer": "Lenovo",
        "model": "ThinkPad T14",
        "serial_number": "PRIVATE-SERIAL",
        "assigned_employee_id": employee_id,
    }
    db_json.DB["asset_assignments"][f"ASG-{asset_id}"] = {
        "assignment_id": f"ASG-{asset_id}",
        "asset_id": asset_id,
        "employee_id": employee_id,
        "assignment_date": "2026-12-01",
        "due_date": "2027-12-01",
        "condition_at_handover": "Good",
        "status": status,
    }


def test_employee_sees_only_their_active_assignments(data_dir):
    add_assigned_asset("E001", "HW-EMP-1")
    add_assigned_asset("E002", "HW-EMP-2")
    add_assigned_asset("E001", "HW-EMP-3", "Returned")
    result = employee_service.get_my_assigned_assets("E001")
    assert [row["asset"]["asset_id"] for row in result] == ["HW-EMP-1"]


def test_employee_can_view_own_asset_details_without_private_serial(data_dir):
    add_assigned_asset()
    result = employee_service.get_my_asset_details("E001", "hw-emp-1")
    assert result["title"] == "Development Laptop"
    assert result["assignment"]["assignment_id"] == "ASG-HW-EMP-1"
    assert "serial_number" not in result


def test_employee_cannot_view_another_employees_asset(data_dir):
    add_assigned_asset("E002", "HW-EMP-2")
    with pytest.raises(employee_service.EmployeeAssetNotAssigned):
        employee_service.get_my_asset_details("E001", "HW-EMP-2")


def test_employee_cannot_view_returned_asset(data_dir):
    add_assigned_asset(status="Returned")
    with pytest.raises(employee_service.EmployeeAssetNotAssigned):
        employee_service.get_my_asset_details("E001", "HW-EMP-1")


def test_support_and_replacement_requests_are_saved_and_audited(data_dir):
    add_assigned_asset()
    support = employee_service.submit_support_request("E001", "HW-EMP-1", "Screen flickers", "High")
    replacement = employee_service.submit_replacement_request("E001", "HW-EMP-1", "Repeated faults")
    assert support["request_type"] == "Support"
    assert support["details"]["urgency"] == "High"
    assert replacement["request_type"] == "Replacement"
    assert len(db_json.DB["audit_logs"]) == 2
    assert len(employee_service.get_my_requests("E001")) == 2


def test_employee_cannot_raise_asset_request_for_someone_elses_asset(data_dir):
    add_assigned_asset("E002", "HW-EMP-2")
    with pytest.raises(employee_service.EmployeeAssetNotAssigned):
        employee_service.submit_support_request("E001", "HW-EMP-2", "Broken")


def test_receipt_acknowledgement_is_unique_per_assignment(data_dir):
    add_assigned_asset()
    result = employee_service.acknowledge_asset_receipt("E001", "HW-EMP-1", "Good", "Received")
    assert result["condition_received"] == "Good"
    with pytest.raises(employee_service.EmployeeRequestConflict):
        employee_service.acknowledge_asset_receipt("E001", "HW-EMP-1", "Fair")


def test_lost_stolen_report_validates_incident_type(data_dir):
    add_assigned_asset()
    result = employee_service.report_lost_or_stolen_asset("E001", "HW-EMP-1", "Stolen", "Taken from desk")
    assert result["details"]["incident_type"] == "Stolen"
    with pytest.raises(ValueError):
        employee_service.report_lost_or_stolen_asset("E001", "HW-EMP-1", "Missing", "Unknown")


def test_temporary_loan_rejects_invalid_date_range(data_dir):
    from datetime import date
    with pytest.raises(ValueError, match="Loan end date"):
        employee_service.request_temporary_loan("E001", "Laptop", "Travel", date(2027, 2, 2), date(2027, 2, 1))


def test_temporary_loan_is_submitted(data_dir):
    from datetime import date
    add_assigned_asset()
    result = employee_service.request_temporary_loan("E001", "Laptop", "Training", date(2027, 1, 2), date(2027, 1, 5))
    assert result["request_type"] == "Temporary Loan"
    assert result["details"]["equipment_type"] == "Laptop"


def test_return_request_does_not_change_inventory_until_manager_records_return(data_dir):
    add_assigned_asset()
    result = employee_service.request_asset_return("E001", "HW-EMP-1", "Good", "No longer needed")
    assert result["request_type"] == "Return"
    assert db_json.DB["hardware_assets"]["HW-EMP-1"]["status"] == "Assigned"


def test_condition_feedback_validates_rating_and_saves(data_dir):
    add_assigned_asset()
    result = employee_service.submit_condition_feedback("E001", "HW-EMP-1", "Fair", 4, "Battery is weaker")
    assert result["rating"] == 4
    with pytest.raises(ValueError):
        employee_service.submit_condition_feedback("E001", "HW-EMP-1", "Fair", 6, "Bad rating")


def test_asset_manager_can_update_employee_request(data_dir):
    add_assigned_asset()
    request = employee_service.submit_support_request("E001", "HW-EMP-1", "Keyboard issue")
    updated = employee_service.update_employee_request(request["request_id"], "In Progress", "Assigned to support", "manager-1")
    assert updated["status"] == "In Progress"
    closed = employee_service.update_employee_request(request["request_id"], "Rejected", "Not approved", "manager-1")
    assert closed["status"] == "Rejected"
    with pytest.raises(employee_service.EmployeeRequestConflict):
        employee_service.update_employee_request(request["request_id"], "Completed", "Closed", "manager-1")


def test_employee_role_opens_terminal_menu(cli):
    code, output = cli("franklin", "Passw0rd!23", "1", "0", "x")
    assert code == 0
    assert "Employee - Franklin Nosike" in output
    assert "View my assigned IT assets" in output
    assert "Submit an issue or support request" in output
    assert "Submit asset condition feedback" in output


def test_employee_terminal_actions_submit_each_request_type(data_dir, monkeypatch):
    from datetime import date
    from terminal import employee as terminal_employee

    add_assigned_asset()
    menu = terminal_employee.EmployeeMenu({"employee_id": "E001", "full_name": "Test Employee"}, None)
    answers = iter(["HW-EMP-1", "Screen is flickering", "HW-EMP-1", "Battery failure",
                    "HW-EMP-1", "Received with scratches", "HW-EMP-1", "Taken from desk",
                    "Laptop", "Training", "HW-EMP-1", "Return notes", "HW-EMP-1", "Battery is weak"])
    monkeypatch.setattr(terminal_employee, "ask", lambda *args, **kwargs: next(answers))
    choices = iter(["High", "Fair", "Stolen", "Damaged", "Good"])
    monkeypatch.setattr(terminal_employee, "ask_choice", lambda *args, **kwargs: next(choices))
    dates = iter([date(2027, 1, 2), date(2027, 1, 5), date(2027, 1, 6)])
    monkeypatch.setattr(terminal_employee, "ask_date", lambda *args, **kwargs: next(dates))
    monkeypatch.setattr(terminal_employee, "ask_int", lambda *args, **kwargs: 4)
    monkeypatch.setattr(terminal_employee, "table", lambda *args, **kwargs: None)
    monkeypatch.setattr(terminal_employee, "details", lambda *args, **kwargs: None)
    monkeypatch.setattr(terminal_employee, "out", lambda *args, **kwargs: None)

    menu.submit_support_request()
    menu.submit_replacement_request()
    menu.acknowledge_receipt()
    menu.report_lost_stolen()
    menu.request_loan()
    menu.request_return()
    menu.submit_condition_feedback()

    assert len(db_json.DB["employee_requests"]) == 5
    assert len(db_json.DB["asset_acknowledgements"]) == 1
    assert len(db_json.DB["asset_condition_feedback"]) == 1


def test_employee_terminal_asset_views_and_request_history(data_dir, monkeypatch):
    from terminal import employee as terminal_employee

    add_assigned_asset()
    menu = terminal_employee.EmployeeMenu({"employee_id": "E001", "full_name": "Test Employee"}, None)
    monkeypatch.setattr(terminal_employee, "table", lambda *args, **kwargs: None)
    monkeypatch.setattr(terminal_employee, "details", lambda *args, **kwargs: None)
    monkeypatch.setattr(terminal_employee, "out", lambda *args, **kwargs: None)
    answers = iter(["HW-EMP-1", "HW-EMP-1"])
    monkeypatch.setattr(terminal_employee, "ask", lambda *args, **kwargs: next(answers))
    menu.view_assigned_assets()
    menu.view_asset_details()
    request = employee_service.submit_support_request("E001", "HW-EMP-1", "Keyboard")
    monkeypatch.setattr(terminal_employee, "ask", lambda *args, **kwargs: request["request_id"])
    menu.view_my_requests()
