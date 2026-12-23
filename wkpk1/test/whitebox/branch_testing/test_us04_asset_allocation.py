"""Assignment service, persistence and terminal branches."""
from copy import deepcopy
from unittest.mock import patch


import pytest

from wkpk1.test.custody import ACTOR, assign, check_holder, inventory, unchanged
from database import db_json
from models.asset_request import AssetAssignmentRequest
from services import asset_service


@pytest.fixture
def service_data(tmp_path, monkeypatch):
    original_db = deepcopy(db_json.DB)

    monkeypatch.setattr(
        db_json,
        "DB_FILE_PATH",
        tmp_path / "service_test_db.json",
    )

    db_json.DB.clear()
    db_json.DB.update({
        "hardware_assets": {
            "HW-001": {
                "asset_id": "HW-001",
                "category": "Hardware",
                "title": "Test Laptop",
                "status": "Available",
                "assigned_employee_id": None,
            }
        },
        "software_assets": {},
        "employees": {
            "EMP-001": {
                "employee_id": "EMP-001",
                "status": "Active",
            }
        },
        "asset_assignments": {},
        "audit_logs": {},
    })

    try:
        yield
    finally:
        db_json.DB.clear()
        db_json.DB.update(original_db)


def test_successful_assignment_service(service_data):
    request = AssetAssignmentRequest(
        employee_id="EMP-001"
    )

    result = asset_service.assign_asset(
        "HW-001", request, "MANAGER-001"
    )

    assert result["status"] == "Active"
    assert result["assigned_by"] == "MANAGER-001"


def test_save_failure_rolls_back(service_data):
    request = AssetAssignmentRequest(
        employee_id="EMP-001"
    )

    original_asset = deepcopy(
        db_json.DB["hardware_assets"]["HW-001"]
    )

    with patch.object(
        db_json,
        "save_db",
        side_effect=OSError("Simulated save failure"),
    ):
        with pytest.raises(OSError):
            asset_service.assign_asset(
                "HW-001", request, "MANAGER-001"
            )

    assert (
        db_json.DB["hardware_assets"]["HW-001"]
        == original_asset
    )
    assert db_json.DB["asset_assignments"] == {}
    assert db_json.DB["audit_logs"] == {}


def test_missing_actor_rejected(service_data):
    request = AssetAssignmentRequest(
        employee_id="EMP-001"
    )

    with pytest.raises(PermissionError):
        asset_service.assign_asset(
            "HW-001", request, ""
        )


def test_active_assignment_conflict(service_data):
    request = AssetAssignmentRequest(
        employee_id="EMP-001"
    )

    asset_service.assign_asset(
        "HW-001", request, "MANAGER-001"
    )

    with pytest.raises(
        asset_service.AssetAssignmentConflict
    ):
        asset_service.assign_asset(
            "HW-001", request, "MANAGER-001"
        )

@pytest.mark.parametrize("guard", ["unavailable", "employee_link", "active_relationship"])
def test_us04_independent_conflict_guards(service_data, guard):
    # Set one blocker per row so an earlier rejection cannot hide a missing later check.
    asset = db_json.DB["hardware_assets"]["HW-001"]
    if guard == "unavailable":
        asset["status"] = "Under Maintenance"
    elif guard == "employee_link":
        asset["assigned_employee_id"] = "EMP-002"
    else:
        db_json.DB["asset_assignments"]["existing"] = {
            "asset_id": "HW-001", "status": "Active", "employee_id": "EMP-002",
        }
    before = deepcopy(db_json.DB)
    with patch.object(db_json, "save_db") as save:
        with pytest.raises(asset_service.AssetAssignmentConflict):
            asset_service.assign_asset("HW-001", AssetAssignmentRequest(employee_id="EMP-001"), "2")
        save.assert_not_called()
    assert db_json.DB == before


def test_us04_atomic_replace_failure_preserves_disk_and_memory(service_data):
    db_json.save_db()
    before = deepcopy(db_json.DB)
    disk = db_json.DB_FILE_PATH.read_bytes()
    with patch.object(db_json.os, "replace", side_effect=OSError("write failed")):
        with pytest.raises(OSError, match="write failed"):
            asset_service.assign_asset("HW-001", AssetAssignmentRequest(employee_id="EMP-001"), "2")
    assert db_json.DB == before
    assert db_json.DB_FILE_PATH.read_bytes() == disk


def test_lookup_and_eligibility_exits(inventory):
    key = inventory["Software"]
    for candidate in ("absent", key):
        with unchanged(asset_service.AssetAssignmentNotFound):
            asset_service.get_current_asset_assignment(candidate)
    for candidate, employee, error in [
        ("missing", "E1", asset_service.AssetAssignmentNotFound),
        (key, "missing", asset_service.EmployeeNotFound),
        (key, "E3", asset_service.EmployeeNotEligible),
    ]:
        with unchanged(error):
            assign(candidate, employee)
    assign(key)
    check_holder(key, "E1", "ASSET_ASSIGNED")


def test_manager_api_decisions(inventory):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from routes.asset import router

    app = FastAPI()
    app.include_router(router)
    key = inventory["Hardware"]
    url = f"/assets/{key}/assign"
    with TestClient(app) as client:
        for user, expected in [
            (None, 401),
            ({"role": "Employee"}, 403),
            ({"role": "Asset Manager"}, 401),
        ]:
            client.app_state["user"] = user
            assert client.get(url + "ment").status_code == expected
        client.app_state["user"] = {"role": "Asset Manager", "user_id": ACTOR}
        assert client.get(url + "ment").status_code == 404
        # Once E1 succeeds, E2 must hit the occupied-asset branch.
        for employee, expected in [("missing", 404), ("E3", 409), ("E1", 201), ("E2", 409)]:
            response = client.post(url, json={"employee_id": employee})
            assert response.status_code == expected
        assert client.get(url + "ment").json()["employee_id"] == "E1"
    check_holder(key, "E1", "ASSET_ASSIGNED")


def test_terminal_selection_and_cancel(inventory, monkeypatch, capsys):
    from terminal.asset_manager import AssetManagerMenu
    from terminal.ui import Logout

    key = inventory["Software"]
    answers = [
        "6",
        "bad",
        "1",
        "b",
        "1",
        "missing",
        key.lower(),
        "",
        "e1",
        "invalid",
        "2024-02-29",
        "",
        "",
        "desk",
        "2",
        "2",
        "0",
        "0",
    ]
    monkeypatch.setattr("builtins.input", lambda prompt: answers.pop(0))
    with pytest.raises(Logout):
        AssetManagerMenu({"user_id": ACTOR, "full_name": "Manager"}, None).run()
    output = capsys.readouterr().out
    assert "Cancelled" in output and "Use the format" in output
    assert "Assignment date" in output and "desk" in output
    check_holder(key, "E1", "ASSET_ASSIGNED")


def test_first_use_and_repeat_seed(tmp_path, monkeypatch, inventory):
    from database.seed import seed
    from wkpk1.test.custody import menu_session

    monkeypatch.setenv("ITAM_DATA_DIR", str(tmp_path))
    monkeypatch.setattr(db_json, "DB_FILE_PATH", tmp_path / "fresh.json")
    seed("Example-Only-904!")
    db_json.DB["employees"]["E001"]["status"] = "Inactive"
    db_json.save_db()
    seed("Example-Only-904!")
    assert db_json.load_db()["employees"]["E001"]["status"] == "Inactive"
    assert "no assets" in menu_session(["1"])


def test_eof_aborts_partial_assignment(inventory):
    from wkpk1.test.custody import menu_session

    before = db_json.DB_FILE_PATH.read_bytes()
    text = menu_session(["1", "1", "E1"], interactive=True, eof=True)
    assert "Assignment date" in text
    assert db_json.DB_FILE_PATH.read_bytes() == before
    assert not db_json.DB["asset_assignments"]


def test_invalid_date_and_empty_directory_branches(inventory):
    from wkpk1.test.custody import menu_session

    key = inventory["Hardware"]
    text = menu_session(["1", "1", "E1", "2024-03-02", "2024-03-01", "", "", "2", key])
    assert "Due date cannot be before" in text and "No active assignment" in text
    db_json.DB["employees"].clear()
    db_json.save_db()
    assert "no employees" in menu_session(["1", "1"])
    assert not db_json.load_db()["asset_assignments"]


def test_blank_date_with_and_without_prompt_default(monkeypatch):
    """Shared date prompt contract. Allocation itself supplies no default."""
    from datetime import date
    from terminal.ui import ask_date

    monkeypatch.setattr("builtins.input", lambda prompt: "")
    assert ask_date("Assignment date", required=False) is None
    assert ask_date("Assignment date", default="2024-02-29") == date(2024, 2, 29)
