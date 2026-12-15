"""US-05 #6 • condition branches and rollback after custody changes."""
from copy import deepcopy
from datetime import date
from unittest.mock import patch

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
