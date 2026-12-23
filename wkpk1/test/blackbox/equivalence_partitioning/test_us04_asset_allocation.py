"""US-04 #5 • terminal workflow and assignment API equivalence classes."""
import os
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from database.seed import seed
from wkpk1.test.custody import assign, inventory, unchanged
from routes.asset import get_current_asset_manager, router
from terminal.asset_manager import AssetManagerMenu
from terminal.ui import Logout
from wkpk1.test.registration import (
    HW, SW, HardwareRegistrationRequest, Registration, SoftwareRegistrationRequest,
    db_json, service,
)


class Allocation(Registration):
    def setUp(self):
        super().setUp()
        self.hw = service.register_asset(HardwareRegistrationRequest(**HW), "2")["asset_id"]
        self.sw = service.register_asset(SoftwareRegistrationRequest(**SW), "2")["asset_id"]
        app = FastAPI()
        app.include_router(router)
        app.dependency_overrides[get_current_asset_manager] = lambda: "2"
        self.client = self.enterContext(TestClient(app))

    def test_terminal_hardware_and_software_persist(self):
        with patch.dict(os.environ, ITAM_DATA_DIR=str(db_json.DB_FILE_PATH.parent)):
            seed("Passw0rd!23")
        menu = AssetManagerMenu({"full_name": "Manager", "user_id": "2"}, None)
        answers = [
            "6", "1", "invalid", "1", "e001", "", "", "Good", "Desk 4",
            "1", self.sw.lower(), "E002", "2026-01-01", "2026-01-01", "", "",
            "2", self.hw, "0", "0",
        ]
        output = StringIO()
        with patch("builtins.input", side_effect=answers), redirect_stdout(output):
            with self.assertRaises(Logout):
                menu.run()
        self.assertIn("Enter a row number", output.getvalue())
        self.assertIn("Desk 4", output.getvalue())
        db = db_json.load_db()
        events = [e for e in db["audit_logs"].values() if e["event_type"] == "ASSET_ASSIGNED"]
        self.assertEqual(len(events), 2)
        self.assertEqual(len(db["asset_assignments"]), 2)
        for key, employee, collection in (
            (self.hw, "E001", "hardware_assets"), (self.sw, "E002", "software_assets"),
        ):
            asset = db[collection][key]
            self.assertEqual((asset["status"], asset["assigned_employee_id"]), ("Assigned", employee))
            response = self.client.get(f"/assets/{key}/assignment")
            self.assertEqual(response.status_code, 200)
            row = response.json()
            self.assertEqual((row["status"], row["employee_id"], row["assigned_by"]), ("Active", employee, "2"))
            event, = [e for e in events if e["asset_id"] == key]
            self.assertEqual(event["assignment_id"], row["assignment_id"])
            self.assertEqual((event["performed_by"], event["employee_id"]), ("2", employee))
            if key == self.hw:
                self.assertEqual(row["condition_at_handover"], "Good")
                self.assertEqual(row["assignment_date"], row["created_at"][:10])
            else:
                self.assertEqual(row["assignment_date"], "2026-01-01")
                self.assertEqual(row["due_date"], "2026-01-01")

    def reject(self, key, employee, status, **dates):
        before = deepcopy(db_json.DB)
        disk = db_json.DB_FILE_PATH.read_bytes()
        response = self.client.post(f"/assets/{key}/assign", json=dict(employee_id=employee, **dates))
        self.assertEqual(response.status_code, status)
        self.assertEqual(db_json.DB, before)
        self.assertEqual(db_json.DB_FILE_PATH.read_bytes(), disk)

    def test_invalid_ids_eligibility_and_date_order(self):
        db_json.DB["employees"].update(E1={"status": "Active"}, E2={"status": "Inactive"})
        db_json.save_db()
        self.assertEqual(self.client.get(f"/assets/{self.hw}/assignment").status_code, 404)
        self.reject("HW-MISSING", "E1", 404)
        self.reject(self.hw, "MISSING", 404)
        self.reject(self.hw, "E2", 409)
        self.reject(self.hw, "E1", 422, assignment_date="2026-02-01", due_date="2026-01-31")

    def test_duplicate_and_conflicting_employee(self):
        # Contrast a repeat request with a second claimant while the original loan is active.
        db_json.DB["employees"].update(E1={"status": "Active"}, E2={"status": "Active"})
        result = self.client.post(f"/assets/{self.sw}/assign", json={"employee_id": "E1"})
        self.assertEqual(result.status_code, 201)
        self.reject(self.sw, "E1", 409)
        self.reject(self.sw, "E2", 409)


# Service partitions outside the API: unknown asset, unassigned asset and live custody.
def test_current_assignment_classes(inventory):
    key = inventory["Software"]
    for candidate in ("missing", key):
        with unchanged(service.AssetAssignmentNotFound):
            service.get_current_asset_assignment(candidate)
    row = assign(key)
    snapshot = service.get_current_asset_assignment(key)
    snapshot["employee_id"] = "edited"
    assert service.get_current_asset_assignment(key) == row
    assert db_json.load_db()["asset_assignments"][row["assignment_id"]] == row
