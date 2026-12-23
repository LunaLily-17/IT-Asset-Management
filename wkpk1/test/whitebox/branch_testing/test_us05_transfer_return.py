"""US-05 #6 • condition branches and rollback after custody changes."""
from copy import deepcopy
from datetime import date
from unittest.mock import patch

import pytest

from wkpk1.test.custody import ACTOR, START, assign, check_holder, inventory, transfer, unchanged
from models.asset_lifecycle_schema import AssetTransferRequest
from models.asset_request import AssetAssignmentRequest
from services import asset_lifecycle_service as lifecycle
from wkpk1.test.registration import HW, HardwareRegistrationRequest, Registration, db_json, service


class ReturnBranches(Registration):
    def test_condition_partitions(self):
        for condition in ("Good", "Fair"):
            self.assertEqual(lifecycle.status_after_return(condition), "Available")
        for condition in ("Poor", "Damaged"):
            self.assertEqual(lifecycle.status_after_return(condition), "Under Maintenance")

    def test_transfer_rollback_when_atomic_save_fails(self):
        # Fail the final file swap to check that the old loan survives the transfer.
        db_json.DB["employees"].update(E1={"status": "Active"}, E2={"status": "Active"})
        key = service.register_asset(HardwareRegistrationRequest(**HW), "2")["asset_id"]
        old = service.assign_asset(key, AssetAssignmentRequest(employee_id="E1"), "2")
        before = deepcopy(db_json.DB)
        disk = db_json.DB_FILE_PATH.read_bytes()
        with patch.object(db_json.os, "replace", side_effect=OSError("save failed")):
            with self.assertRaisesRegex(OSError, "save failed"):
                lifecycle.transfer_asset(key, AssetTransferRequest(to_employee_id="E2"), "2")
        self.assertEqual(db_json.DB, before)
        self.assertEqual(db_json.DB_FILE_PATH.read_bytes(), disk)
        db_json.load_db()
        self.assertEqual(service.get_current_asset_assignment(key), before["asset_assignments"][old["assignment_id"]])

    def test_invalid_due_date(self):
        with self.assertRaisesRegex(ValueError, "Due date"):
            AssetTransferRequest(to_employee_id="E2", transfer_date=date(2025, 1, 2), due_date=date(2025, 1, 1))


@pytest.mark.parametrize("action", ["transfer", "return"])
def test_guard_exits_and_rollback(inventory, action):
    key = inventory["Software"]

    def submit(candidate, actor=ACTOR):
        if action == "transfer":
            return transfer(candidate, actor=actor)
        return lifecycle.record_return(candidate, START, "Good", None, actor)

    with unchanged(PermissionError):
        submit(key, " ")
    with unchanged(lifecycle.AssetNotFound):
        submit("unknown")
    with unchanged(service.AssetAssignmentNotFound):
        submit(key)
    assign(key)
    with patch.object(
        lifecycle.audit_service, "new_audit_entry", side_effect=OSError("audit unavailable")
    ):
        with unchanged(OSError):
            submit(key)
    if action == "transfer":
        for target, error in [
            ("E1", service.AssetAssignmentConflict),
            ("E3", service.EmployeeNotEligible),
            ("unknown", service.EmployeeNotFound),
        ]:
            with unchanged(error):
                transfer(key, target)
        with unchanged(ValueError):
            transfer(key, when=None, due=date(2000, 1, 1))
        submit(key)
        check_holder(key, "E2", "ASSET_TRANSFERRED")
    else:
        with unchanged(ValueError):
            lifecycle.record_return(key, date(2000, 1, 1), "Fair", None, ACTOR)
        submit(key)
        check_holder(key, None, "ASSET_RETURNED")
        assert service.get_asset(key)["status"] == "Available"


def test_recover_then_transfer_and_return(inventory, monkeypatch, capsys):
    from terminal.asset_manager import AssetManagerMenu
    from terminal.ui import Logout

    key = inventory["Hardware"]
    assign(key)
    answers = [
        "6",
        "9",
        "4",
        "bad-id",
        "1",
        "E2",
        "bad-date",
        "2024-03-01",
        "2024-03-04",
        "Fair",
        "loan",
        "3",
        key.lower(),
        "2024-03-02",
        "unknown",
        "damaged",
        "screen",
        "3",
        "0",
        "0",
    ]
    monkeypatch.setattr("builtins.input", lambda prompt: answers.pop(0))
    with pytest.raises(Logout):
        AssetManagerMenu({"user_id": ACTOR, "full_name": "Manager"}, None).run()
    output = capsys.readouterr().out
    for fragment in (
        "Enter a row number",
        "Use the format",
        "Transferred",
        "Choose a number",
        "Under Maintenance",
        "no assets",
    ):
        assert fragment in output
    check_holder(key, None, "ASSET_RETURNED")
    assert service.get_asset(key)["status"] == "Under Maintenance"


def test_eof_and_unknown_menu_input_preserve_holder(inventory):
    from wkpk1.test.custody import menu_session

    key = inventory["Hardware"]
    assign(key)
    text = menu_session(["not-a-number", "3", "1"], interactive=True, eof=True)
    assert "Please enter a number" in text and "Return date" in text
    check_holder(key, "E1", "ASSET_ASSIGNED")


def test_terminal_storage_failure_is_reported(inventory):
    from wkpk1.test.custody import menu_session

    key = inventory["Hardware"]
    assign(key)
    before = db_json.DB_FILE_PATH.read_bytes()
    with patch.object(db_json.os, "replace", side_effect=OSError("disk full")):
        text = menu_session(["3", "1", "", "1", ""])
    assert "disk full" in text and "Return recorded" not in text
    assert db_json.DB_FILE_PATH.read_bytes() == before
    check_holder(key, "E1", "ASSET_ASSIGNED")


def test_cancel_and_retry_after_invalid_due_date(inventory):
    from wkpk1.test.custody import menu_session

    key = inventory["Hardware"]
    assign(key)
    output = menu_session(
        ["3", "b", "4", "1", "", "E2", "2024-03-01", "2024-02-28", "", "", "3", key, "", "1", ""]
    )
    assert "Cancelled" in output and "Due date cannot be before" in output
    check_holder(key, None, "ASSET_RETURNED")


def test_exit_after_transfer_does_not_undo_handover(inventory):
    from wkpk1.test.custody import menu_session

    key = inventory["Hardware"]
    assign(key)
    text = menu_session(["4", key, "E2", "", "", "", "", "x"], eof=True)
    assert "Transferred" in text
    check_holder(key, "E2", "ASSET_TRANSFERRED")
