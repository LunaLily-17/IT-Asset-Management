"""US-04 #5 • allocation prompts and durable employee records."""

from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
import os
from unittest.mock import patch

import pytest

from wkpk1.test.custody import ACTOR, assign, check_holder, inventory, unchanged
from database.seed import seed
from terminal.asset_manager import AssetManagerMenu
from terminal.ui import ExitApp
from wkpk1.test.registration import (
    HW,
    HardwareRegistrationRequest,
    Registration,
    db_json,
    service,
)


class AllocationRecovery(Registration):
    def test_reseed_preserves_inactive_employee_and_rolls_back_failed_save(self):
        with patch.dict(os.environ, ITAM_DATA_DIR=str(db_json.DB_FILE_PATH.parent)):
            seed("Passw0rd!23")
            db_json.DB["employees"]["E001"]["status"] = "Inactive"
            del db_json.DB["employees"]["E002"]
            db_json.save_db()
            before = deepcopy(db_json.DB)
            with patch.object(
                db_json.os, "replace", side_effect=OSError("storage full")
            ):
                with self.assertRaisesRegex(OSError, "storage full"):
                    seed("Passw0rd!23")
            self.assertEqual(db_json.DB, before)
            self.assertEqual(db_json.load_db(), before)
            seed("Passw0rd!23")
            employees = db_json.load_db()["employees"]
            self.assertEqual(employees["E001"]["status"], "Inactive")
            self.assertEqual(employees["E002"]["status"], "Active")

    def test_first_load_and_malformed_assignment_store(self):
        # Initialise a missing store but never overwrite a malformed one.
        path = db_json.DB_FILE_PATH.with_name("first-use.json")
        with patch.object(db_json, "DB_FILE_PATH", path):
            self.assertEqual(db_json.load_db()["asset_assignments"], {})
            for invalid in ("[]", '{"asset_assignments": []}'):
                path.write_text(invalid)
                with self.assertRaises(ValueError):
                    db_json.load_db()
                self.assertEqual(path.read_text(), invalid)

    def session(self, *keys, failure=False):
        output = StringIO()
        menu = AssetManagerMenu({"user_id": "2"}, None)
        with redirect_stdout(output), patch(
            "builtins.input", side_effect=[*keys, "x"]
        ), self.assertRaises(ExitApp):
            menu.assignment_menu()
        self.assertEqual("Something went wrong" in output.getvalue(), failure)
        return output.getvalue()

    def test_missing_inventory_and_employee_then_cancel(self):
        self.assertIn("no assets", self.session("1"))
        key = service.register_asset(HardwareRegistrationRequest(**HW), "2")["asset_id"]
        self.assertIn("no employees", self.session("1", "1"))
        db_json.DB["employees"]["E1"] = {"status": "Active"}
        db_json.save_db()
        disk = db_json.DB_FILE_PATH.read_bytes()
        text = self.session("9", "1", "1", "", "b", "2", key)
        self.assertIn("This field is required", text)
        self.assertIn("Cancelled.", text)
        self.assertIn("No active assignment", text)
        self.assertEqual(db_json.DB_FILE_PATH.read_bytes(), disk)
        self.assertFalse(db_json.DB["asset_assignments"])

    def test_terminal_invalid_dates_and_storage_failure_leave_asset_available(self):
        key = service.register_asset(HardwareRegistrationRequest(**HW), "2")["asset_id"]
        db_json.DB["employees"]["E1"] = {"status": "Active"}
        db_json.save_db()
        before = deepcopy(db_json.DB)
        with patch.object(db_json.os, "replace", side_effect=OSError("storage full")):
            text = self.session(
                "1",
                key,
                "E1",
                "bad",
                "today",
                "2000-01-01",
                "",
                "",
                "1",
                key,
                "E1",
                "",
                "",
                "",
                "",
                failure=True,
            )
        self.assertIn("Use the format", text)
        self.assertIn("Due date cannot be before", text)
        self.assertIn("storage full", text)
        self.assertEqual(db_json.DB, before)
        self.assertEqual(db_json.load_db(), before)


def test_successful_terminal_lookup_and_assignment(inventory, monkeypatch, capsys):
    from terminal.ui import Logout

    key = inventory["Hardware"]
    answers = [
        "6",
        "1",
        key,
        "E1",
        "2024-02-29",
        "2024-03-02",
        "Good",
        "new loan",
        "2",
        "1",
        "0",
        "0",
    ]
    monkeypatch.setattr("builtins.input", lambda prompt: answers.pop(0))
    with pytest.raises(Logout):
        AssetManagerMenu({"full_name": "Manager", "user_id": ACTOR}, None).run()
    entry = check_holder(key, "E1", "ASSET_ASSIGNED")
    text = capsys.readouterr().out
    assert entry["assignment_id"] in text and "new loan" in text
    assert service.get_current_asset_assignment(key)["due_date"] == "2024-03-02"
    with unchanged(service.AssetAssignmentConflict):
        assign(key, "E2")
    with unchanged(service.AssetAssignmentNotFound):
        service.get_current_asset_assignment("unknown")


def test_assignment_display_long_values(capsys):
    from terminal.ui import details

    details(
        {"notes": ["a" * 40, "b" * 40], "active": True, "tags": ["a", "b"], "location": "x" * 90},
        title="Assignment details",
    )
    text = capsys.readouterr().out
    assert "Assignment details" in text and "yes" in text and "a, b" in text
    assert "x" * 79 + "…" in text and "- " + "b" * 40 in text


def test_existing_software_loan_read_through_api(inventory):
    """An unauthorised lookup cannot change a persisted assignment."""
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from routes.asset import router

    app = FastAPI()
    app.include_router(router)
    key = inventory["Software"]
    loan = assign(key)
    disk = db_json.DB_FILE_PATH.read_bytes()
    with TestClient(app) as client:
        url = f"/assets/{key}/assignment"
        assert client.get(url).status_code == 401
        client.app_state["user"] = {"role": "Employee", "user_id": "3"}
        assert client.get(url).status_code == 403
        client.app_state["user"] = {"role": "Asset Manager", "user_id": ACTOR}
        assert client.get(url).json()["assignment_id"] == loan["assignment_id"]
    assert db_json.DB_FILE_PATH.read_bytes() == disk
