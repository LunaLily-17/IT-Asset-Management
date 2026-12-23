from datetime import datetime

from models.asset_request import AssetAssignmentRequest
from wkpk1.test.asset_update import Update, db_json, life, service


class EditClasses(Update):
    def test_hardware_history_and_reload(self):
        edits = dict(title="Workstation", location="Lab", supplier="Direct", cost=100,
                     manufacturer="HP", model="Pro", purchase_date="2024-02-29", warranty_expiry="2027-01-01")
        before = service.get_asset(self.hw)
        result = life.update_asset(self.hw, edits, 42)
        db_json.load_db()
        self.assertEqual(service.get_asset(self.hw), result)
        self.assertEqual(result, before | edits | {"updated_at": result["updated_at"]})
        event, = self.events()
        self.assertEqual((event["asset_id"], event["performed_by"]), (self.hw, "42"))
        self.assertIsNotNone(datetime.fromisoformat(event["timestamp"]).tzinfo)
        self.assertEqual(event["changes"], {k: {"old": before.get(k), "new": v} for k, v in edits.items()})

    def test_software_single_field(self):
        before = service.get_asset(self.sw)
        result = life.update_asset(self.sw, {"version": " 2 "}, "42")
        self.assertEqual(result, before | {"version": "2", "updated_at": result["updated_at"]})

    def test_invalid_values(self):
        self.reject(self.hw, {})
        for field in ("title", "location", "manufacturer", "model", "version"):
            for value in (None, "", "  "):
                self.reject(self.sw if field == "version" else self.hw, {field: value})
        for value in ("invalid", "NaN", float("inf"), float("-inf"), float("nan")):
            self.reject(self.hw, {"cost": value})
        for field in ("purchase_date", "warranty_expiry"):
            self.reject(self.hw, {field: "2025-02-29"})

    def test_protected_fields(self):
        for field in ("asset_id", "serial_number", "unique_identifier", "installation_id", "category",
                      "asset_type", "status", "employee_id", "assigned_to", "assignment_id",
                      "vendor", "product", "updated_at", "unknown"):
            self.reject(self.hw, {"title": "Changed", field: "Injected"})

    def test_preserve_custody(self):
        db_json.DB["employees"]["E1"] = {"status": "Active"}
        service.assign_asset(self.hw, AssetAssignmentRequest(employee_id="E1"), "2")
        before = service.get_asset(self.hw)
        assignment = dict(service.find_active_assignment(self.hw))
        result = life.update_asset(self.hw, {"location": "Lab"}, "42")
        db_json.load_db()
        self.assertEqual(result, before | {"location": "Lab", "updated_at": result["updated_at"]})
        self.assertEqual(service.find_active_assignment(self.hw), assignment)


from copy import deepcopy


class ActorIdentity(Update):
    def check_actor(self, actor):
        # All three missing or blank actors must leave inventory and audit intact.
        before = deepcopy(db_json.DB)
        disk = db_json.DB_FILE_PATH.read_bytes()
        try:
            life.update_asset(self.hw, {"title":"Unattributed edit"}, actor)
        except PermissionError:
            rejected = True
        else:
            rejected = False
        checks = {
            "rejected":rejected,
            "inventory unchanged":db_json.DB["hardware_assets"] == before["hardware_assets"],
            "audit unchanged":db_json.DB["audit_logs"] == before["audit_logs"],
            "disk unchanged":db_json.DB_FILE_PATH.read_bytes() == disk,
        }
        self.assertEqual(checks, dict.fromkeys(checks, True))

    def test_missing_actor(self):
        self.check_actor(None)

    def test_empty_actor(self):
        self.check_actor("")

    def test_whitespace_actor(self):
        self.check_actor("  ")
