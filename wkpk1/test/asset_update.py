from copy import deepcopy

from database import db_json
from services import asset_lifecycle_service as life
from wkpk1.test.registration import (
    HW, SW, VM, HardwareRegistrationRequest, Registration, SoftwareRegistrationRequest, service,
)


class Update(Registration):
    def setUp(self):
        super().setUp()
        self.hw = service.register_asset(HardwareRegistrationRequest(**HW), "2")["asset_id"]
        self.vm = service.register_asset(HardwareRegistrationRequest(**VM), "2")["asset_id"]
        self.sw = service.register_asset(SoftwareRegistrationRequest(**SW), "2")["asset_id"]

    def reject(self, key, changes, error=ValueError):
        before = deepcopy(db_json.DB)
        disk = db_json.DB_FILE_PATH.read_bytes()
        with self.assertRaises(error):
            life.update_asset(key, changes, "42")
        self.assertEqual(db_json.DB, before)
        self.assertEqual(db_json.DB_FILE_PATH.read_bytes(), disk)

    def events(self):
        return [e for e in db_json.DB["audit_logs"].values() if e["event_type"] == "ASSET_UPDATED"]
