"""Isolated fixtures for fcn4 Employee user-story testing (US11-US19)."""
import copy
import pytest
from database import db_json

@pytest.fixture
def employee_db(tmp_path, monkeypatch):
    monkeypatch.setattr(db_json, "DB_FILE_PATH", tmp_path / "employee-tests.json")
    with db_json.DB_LOCK:
        original = copy.deepcopy(db_json.DB)
        db_json.DB.clear()
        db_json.DB.update({name: {} for name in db_json.COLLECTIONS})
    db_json.DB["employees"]["E001"] = {"employee_id": "E001", "full_name": "Test Employee", "status": "Active"}
    db_json.DB["employees"]["E002"] = {"employee_id": "E002", "full_name": "Other Employee", "status": "Active"}
    db_json.DB["employees"]["E003"] = {"employee_id": "E003", "full_name": "Inactive Employee", "status": "Inactive"}
    yield db_json.DB
    with db_json.DB_LOCK:
        db_json.DB.clear()
        db_json.DB.update(original)

@pytest.fixture
def assigned_asset(employee_db):
    from database import db_json
    db_json.DB["hardware_assets"]["HW-100"] = {
        "asset_id": "HW-100", "title": "Test Laptop", "category": "Hardware",
        "asset_type": "Laptop", "location": "Birmingham", "status": "Assigned",
        "manufacturer": "Lenovo", "model": "T14", "serial_number": "SECRET-100",
        "assigned_employee_id": "E001"}
    db_json.DB["asset_assignments"]["ASG-100"] = {
        "assignment_id": "ASG-100", "asset_id": "HW-100", "employee_id": "E001",
        "assignment_date": "2026-12-01", "due_date": "2027-12-01",
        "condition_at_handover": "Good", "status": "Active"}
    return "HW-100"
