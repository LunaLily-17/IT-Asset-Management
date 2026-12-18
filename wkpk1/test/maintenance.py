from copy import deepcopy

from database import db_json
from models.asset_lifecycle_schema import MaintenanceCreateRequest, MaintenanceUpdateRequest
from models.asset_request import AssetAssignmentRequest
from wkpk1.test.registration import SW, SoftwareRegistrationRequest
from wkpk1.test.retirement import Retirement, life, service

START = "2024-02-29"
FLOW = {
    "Scheduled": ("In Progress", "Completed", "Cancelled"),
    "In Progress": ("Completed", "Cancelled"),
    "Completed": (),
    "Cancelled": (),
}


def create(**fields):
    defaults = dict(maintenance_type="Repair", description="Replace fan", start_date=START)
    return MaintenanceCreateRequest(**(defaults | fields))


class Maintenance(Retirement):
    def setUp(self):
        super().setUp()
        self.other = service.register_asset(SoftwareRegistrationRequest(**SW), "2")["asset_id"]
        db_json.DB["employees"]["E1"] = {"status": "Active"}
        self.assignment = AssetAssignmentRequest(employee_id="E1")

    def add(self, status="Scheduled", key=None, **fields):
        return life.add_maintenance(key or self.key, create(status=status, **fields), "42")

    def change(self, record, status, **fields):
        request = MaintenanceUpdateRequest(status=status, **fields)
        return life.update_maintenance(record["asset_id"], record["maintenance_id"], request, "43")

    def reject(self, error, action, *args, **kwargs):
        before = deepcopy(db_json.DB)
        disk = db_json.DB_FILE_PATH.read_bytes()
        with self.assertRaises(error):
            action(*args, **kwargs)
        self.assertEqual(db_json.DB, before)
        self.assertEqual(db_json.DB_FILE_PATH.read_bytes(), disk)

    def status(self):
        return service.get_asset(self.key)["status"]
