"""US-05 #6 • custody, date boundaries and recipient eligibility."""
from contextlib import redirect_stdout
from copy import deepcopy
from datetime import date, timedelta
from io import StringIO
from unittest.mock import patch

from models.asset_lifecycle_schema import AssetTransferRequest
from models.asset_request import AssetAssignmentRequest
from services import asset_lifecycle_service as lifecycle
from terminal.asset_manager import AssetManagerMenu
from wkpk1.test.registration import (
    HW, SW, HardwareRegistrationRequest, SoftwareRegistrationRequest, Registration, db_json, service,
)

START = date(2025, 3, 1)
BEFORE = START - timedelta(days=1)
AFTER = START + timedelta(days=1)


class Custody(Registration):
    def setUp(self):
        super().setUp()
        db_json.DB["employees"].update(
            E1={"status": "Active"}, E2={"status": "Active"}, E3={"status": "Inactive"},
        )
        self.key = service.register_asset(HardwareRegistrationRequest(**HW), "2")["asset_id"]
        self.free = service.register_asset(SoftwareRegistrationRequest(**SW), "2")["asset_id"]
        request = AssetAssignmentRequest(employee_id="E1", assignment_date=START)
        self.old = service.assign_asset(self.key, request, "2")["assignment_id"]

    def reject(self, error, action, *args):
        before = deepcopy(db_json.DB)
        disk = db_json.DB_FILE_PATH.read_bytes()
        with self.assertRaises(error):
            action(*args)
        self.assertEqual(db_json.DB, before)
        self.assertEqual(db_json.DB_FILE_PATH.read_bytes(), disk)

    def test_terminal_transfer_then_return(self):
        menu = AssetManagerMenu({"user_id": "2"}, None)
        keys = ["4", "1", "e2", str(AFTER), "", "Good", "Moved",
                "3", self.key, str(AFTER), "Damaged", "Crack", "0"]
        output = StringIO()
        with patch("builtins.input", side_effect=keys), redirect_stdout(output):
            menu.assignment_menu()
        self.assertIn(f"Transferred {self.key} from E1 to E2", output.getvalue())
        self.assertIn("Under Maintenance", output.getvalue())
        db = db_json.load_db()
        old = db["asset_assignments"][self.old]
        self.assertEqual((old["status"], old["employee_id"]), ("Transferred", "E1"))
        self.assertEqual(old["return_date"], str(AFTER))
        new, = [row for key, row in db["asset_assignments"].items() if key != self.old]
        self.assertEqual((new["status"], new["employee_id"]), ("Returned", "E2"))
        self.assertEqual((new["condition_on_return"], new["return_notes"]), ("Damaged", "Crack"))
        self.assertIsNone(service.find_active_assignment(self.key))
        asset = service.get_asset(self.key)
        self.assertEqual(asset["status"], "Under Maintenance")
        self.assertIsNone(asset["assigned_employee_id"])
        history, = db["asset_status_history"].values()
        self.assertEqual((history["previous_status"], history["new_status"]), ("Assigned", "Under Maintenance"))
        events = [e for e in db["audit_logs"].values()
                  if e["event_type"] in ("ASSET_TRANSFERRED", "ASSET_RETURNED")]
        transfer, returned = events
        self.assertEqual(transfer["previous_assignment_id"], self.old)
        self.assertEqual((transfer["from_employee_id"], transfer["employee_id"]), ("E1", "E2"))
        self.assertEqual(returned["condition"], "Damaged")
        for event in events:
            self.assertEqual(event["assignment_id"], new["assignment_id"])
            self.assertEqual(event["performed_by"], "2")

    def test_return_before_on_and_duplicate(self):
        self.reject(ValueError, lifecycle.record_return, self.key, BEFORE, "Good", None, "2")
        result = lifecycle.record_return(self.key, START, "Good", None, "2")
        self.assertEqual(result["return_date"], str(START))
        self.assertEqual(service.get_asset(self.key)["status"], "Available")
        self.reject(service.AssetAssignmentNotFound, lifecycle.record_return,
                    self.key, AFTER, "Good", None, "2")

    def test_software_return_after_assignment(self):
        service.assign_asset(self.free, AssetAssignmentRequest(employee_id="E1", assignment_date=START), "2")
        lifecycle.record_return(self.free, AFTER, "Fair", None, "2")
        db_json.load_db()
        self.assertEqual(service.get_asset(self.free)["status"], "Available")
        self.assertIsNone(service.find_active_assignment(self.free))

    def test_missing_asset_or_assignment(self):
        request = AssetTransferRequest(to_employee_id="E2")
        for key, error in (("HW-MISSING", lifecycle.AssetNotFound), (self.free, service.AssetAssignmentNotFound)):
            with self.subTest(key=key):
                self.reject(error, lifecycle.record_return, key, START, "Good", None, "2")
                self.reject(error, lifecycle.transfer_asset, key, request, "2")

    def test_rejected_recipients(self):
        # Keep custody valid so each recipient class selects its own rejection rule.
        for employee, error in (("E1", service.AssetAssignmentConflict), ("E3", service.EmployeeNotEligible),
                                ("UNKNOWN", service.EmployeeNotFound)):
            with self.subTest(employee=employee):
                request = AssetTransferRequest(to_employee_id=employee)
                self.reject(error, lifecycle.transfer_asset, self.key, request, "2")

    def test_transfer_dates_and_reload(self):
        early = AssetTransferRequest(to_employee_id="E2", transfer_date=BEFORE)
        self.reject(ValueError, lifecycle.transfer_asset, self.key, early, "2")
        request = AssetTransferRequest(to_employee_id="E2", transfer_date=START, due_date=AFTER)
        result = lifecycle.transfer_asset(self.key, request, "2")
        db = db_json.load_db()
        self.assertEqual(service.get_current_asset_assignment(self.key), result["new_assignment"])
        self.assertEqual(result["new_assignment"]["due_date"], str(AFTER))
        self.assertEqual(db["asset_assignments"][self.old]["status"], "Transferred")
        asset = service.get_asset(self.key)
        self.assertEqual((asset["status"], asset["assigned_employee_id"]), ("Assigned", "E2"))

    def test_invalid_actor_and_unknown_condition_preserve_custody(self):
        request = AssetTransferRequest(to_employee_id="E2", transfer_date=START)
        self.reject(PermissionError, lifecycle.record_return, self.key, START, "Good", None, " ")
        self.reject(PermissionError, lifecycle.transfer_asset, self.key, request, None)
        self.reject(ValueError, lifecycle.record_return, self.key, START, "Unknown", None, "2")
        self.assertEqual(service.get_current_asset_assignment(self.key)["assignment_id"], self.old)

    def test_failed_return_preserves_history_and_can_be_retried(self):
        with patch.object(db_json.os, "replace", side_effect=OSError("disk full")):
            self.reject(OSError, lifecycle.record_return, self.key, AFTER, "Poor", "Fault", "2")
        db_json.load_db()
        self.assertEqual(service.get_current_asset_assignment(self.key)["assignment_id"], self.old)
        lifecycle.record_return(self.key, AFTER, "Poor", "Fault", "2")
        db = db_json.load_db()
        self.assertEqual(service.get_asset(self.key)["status"], "Under Maintenance")
        self.assertEqual(len(db["asset_status_history"]), 1)
        events = [e for e in db["audit_logs"].values() if e["event_type"] == "ASSET_RETURNED"]
        self.assertEqual([e["assignment_id"] for e in events], [self.old])

    def test_implicit_transfer_date_rejects_overdue_and_accepts_same_day(self):
        # An omitted transfer date makes today the earliest valid due date.
        from datetime import datetime, timezone

        with patch.object(lifecycle, "_now", return_value=datetime(2025, 3, 2, tzinfo=timezone.utc)):
            overdue = AssetTransferRequest(to_employee_id="E2", due_date=START)
            self.reject(ValueError, lifecycle.transfer_asset, self.key, overdue, "2")
            due_today = AssetTransferRequest(to_employee_id="E2", due_date=AFTER)
            result = lifecycle.transfer_asset(self.key, due_today, "2")
        self.assertEqual(result["closed_assignment"]["return_date"], str(AFTER))
        self.assertEqual(result["new_assignment"]["assignment_date"], str(AFTER))
        self.assertEqual(result["new_assignment"]["due_date"], str(AFTER))
