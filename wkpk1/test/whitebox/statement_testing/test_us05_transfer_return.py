"""US-05 #6 • terminal recovery and persistence checks."""

from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from unittest.mock import patch

import pytest

from wkpk1.test.custody import ACTOR, START, assign, check_holder, inventory, life, transfer, unchanged
from models.asset_request import AssetAssignmentRequest
from terminal.asset_manager import AssetManagerMenu
from terminal.ui import Logout
from wkpk1.test.registration import (
    HW,
    HardwareRegistrationRequest,
    Registration,
    db_json,
    service,
)


class CustodyMenu(Registration):
    def session(self, *answers):
        output = StringIO()
        menu = AssetManagerMenu({"user_id": "2", "full_name": "Manager"}, None)
        with patch(
            "builtins.input", side_effect=["6", *answers, "0", "0"]
        ), redirect_stdout(output), self.assertRaises(Logout):
            menu.run()
        self.assertNotIn("Something went wrong", output.getvalue())
        return output.getvalue()

    def test_empty_inventory_and_invalid_persisted_custody(self):
        path = db_json.DB_FILE_PATH.with_name("custody.json")
        with patch.object(db_json, "DB_FILE_PATH", path):
            db_json.load_db()
            self.assertEqual(self.session("3", "4").count("no assets"), 2)
            self.assertFalse(db_json.DB["audit_logs"])
            for text in ("[]", '{"asset_assignments": "corrupt"}'):
                path.write_text(text)
                with self.assertRaises(ValueError):
                    db_json.load_db()
                self.assertEqual(path.read_text(), text)

    def test_transfer_cancel_missing_recipient_and_bad_dates(self):
        db_json.DB["employees"].update(E1={"status": "Active"}, E2={"status": "Active"})
        key = service.register_asset(HardwareRegistrationRequest(**HW), "2")["asset_id"]
        service.assign_asset(key, AssetAssignmentRequest(employee_id="E1"), "2")
        before = deepcopy(db_json.DB)
        text = self.session(
            "9",
            "4",
            "BAD",
            "1",
            "",
            "b",
            "4",
            key,
            "E2",
            "bad-date",
            "",
            "2000-01-01",
            "",
            "",
            "4",
            "1",
            "missing",
            "",
            "",
            "",
            "",
        )
        for message in (
            "Enter a row number",
            "This field is required",
            "Cancelled.",
            "Use the format",
            "Due date cannot be before",
            "Employee not found",
        ):
            self.assertIn(message, text)
        self.assertEqual(db_json.DB, before)
        self.assertEqual(db_json.load_db(), before)

    def test_return_without_employee_directory_and_duplicate_attempt(self):
        # The loan still identifies the employee after the directory is cleared.
        db_json.DB["employees"]["E1"] = {"status": "Active"}
        key = service.register_asset(HardwareRegistrationRequest(**HW), "2")["asset_id"]
        service.assign_asset(key, AssetAssignmentRequest(employee_id="E1"), "2")
        db_json.DB["employees"].clear()
        db_json.save_db()
        text = self.session("4", key, "3", "1", "", "unknown", "1", "Checked", "3")
        for message in (
            "no employees",
            "Choose a number",
            "Return recorded",
            "no assets",
        ):
            self.assertIn(message, text)
        db = db_json.load_db()
        (record,) = db["asset_assignments"].values()
        self.assertEqual(record["condition_on_return"], "Good")
        self.assertEqual(record["return_notes"], "Checked")
        self.assertEqual(record["employee_id"], "E1")
        self.assertEqual(service.get_asset(key)["status"], "Available")


def test_complete_software_custody_trail(inventory, monkeypatch, capsys):
    key = inventory["Software"]
    old = assign(key)
    answers = [
        "6",
        "4",
        key,
        "E2",
        "2024-03-01",
        "2024-03-06",
        "Good",
        "move",
        "3",
        "1",
        "2024-03-02",
        "Fair",
        "closed",
        "0",
        "0",
    ]
    monkeypatch.setattr("builtins.input", lambda prompt: answers.pop(0))
    with pytest.raises(Logout):
        AssetManagerMenu({"user_id": ACTOR, "full_name": "Manager"}, None).run()
    text = capsys.readouterr().out
    assert "Transferred" in text and "Return recorded" in text
    event = check_holder(key, None, "ASSET_RETURNED")
    rows = db_json.DB["asset_assignments"]
    assert rows[old["assignment_id"]]["status"] == "Transferred"
    assert rows[event["assignment_id"]]["return_notes"] == "closed"
    assert service.get_asset(key)["status"] == "Available"
    assert service.get_asset("invalid") is None
    with unchanged(service.AssetAssignmentNotFound):
        transfer(key)


def test_rejected_dates_and_absent_actors(inventory):
    from datetime import timedelta

    key = inventory["Hardware"]
    assign(key)
    with unchanged(PermissionError):
        transfer(key, actor=None)
    with unchanged(PermissionError):
        life.record_return(key, START, "Good", None, "")
    with unchanged(ValueError):
        transfer(key, when=START - timedelta(days=1))
    with unchanged(ValueError):
        transfer(key, when=None, due=START)
    with unchanged(service.EmployeeNotEligible):
        transfer(key, "E3")
    with unchanged(service.AssetAssignmentConflict):
        transfer(key, "E1")
    with unchanged(life.AssetNotFound):
        transfer("absent")
