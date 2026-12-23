from datetime import datetime

from wkpk1.test.maintenance import Maintenance, START, db_json, life
from wkpk1.test.retirement import DISPOSAL, request


class Records(Maintenance):
    def test_preventive_and_repair(self):
        planned = self.add(maintenance_type="Preventive", vendor="Factory", cost=25)
        self.assertEqual((planned["status"], planned["vendor"], planned["cost"]), ("Scheduled", "Factory", 25))
        repair = self.add("In Progress")
        self.assertEqual(repair["maintenance_type"], "Repair")
        self.assertNotEqual(repair["maintenance_id"], planned["maintenance_id"])
        self.assertEqual(self.status(), "Under Maintenance")

    def test_invalid_requests(self):
        for fields in (dict(maintenance_type="Other"), dict(status="Unknown"), dict(status="Cancelled"),
                       dict(status="Completed"), dict(description=""), dict(description="  "),
                       dict(start_date="2025-02-29")):
            self.reject(ValueError, self.add, **fields)
        for cost in ("bad", float("nan"), float("inf"), float("-inf")):
            self.reject(ValueError, self.add, cost=cost)

    def test_unknown_and_foreign_ids(self):
        self.reject(life.AssetNotFound, self.add, key="missing")
        self.reject(life.AssetNotFound, life.get_maintenance_history, "missing")
        record = self.add()
        for fields in ({"maintenance_id": "missing"}, {"asset_id": self.other}):
            self.reject(life.RecordNotFound, self.change, record | fields, "Completed")

    def test_inactive_assets(self):
        self.record()
        self.reject(life.WorkflowConflict, self.add)
        life.retire_or_dispose(self.key, request("Dispose", **DISPOSAL), "42")
        self.reject(life.WorkflowConflict, self.add, "In Progress")

    def test_audit_and_reload(self):
        planned = self.add()
        active = self.change(planned, "In Progress", notes="Opened")
        done = self.change(active, "Completed", notes="Tested", completion_date=START)
        db = db_json.load_db()
        self.assertEqual(life.get_maintenance_history(self.key), [done])
        self.assertEqual(done["recorded_by"], "42")
        self.assertEqual(done["notes"], [{"note": text, "by": "43", "at": row["updated_at"]}
                                         for text, row in [("Opened", active), ("Tested", done)]])
        events = [e for e in db["audit_logs"].values() if e.get("maintenance_id") == done["maintenance_id"]]
        self.assertEqual([(e["event_type"], e["performed_by"], e.get("previous_status"), e["status"])
                          for e in events], [
            ("MAINTENANCE_RECORDED", "42", None, "Scheduled"),
            ("MAINTENANCE_UPDATED", "43", "Scheduled", "In Progress"),
            ("MAINTENANCE_UPDATED", "43", "In Progress", "Completed"),
        ])
        for event in events:
            self.assertEqual(event["asset_id"], self.key)
            self.assertIsNotNone(datetime.fromisoformat(event["timestamp"]).tzinfo)
        self.assertEqual(self.status(), "Available")


from wkpk1.test.maintenance import db_json, life, service


class IndependentHold(Maintenance):
    def test_manual_hold_with_two_repairs(self):
        # Closing the last repair must preserve the independent reason for the manual hold.
        life.change_lifecycle_status(self.key,"Under Maintenance","Separate inspection","42")
        first, second = self.add("In Progress"),self.add("In Progress")
        self.change(first,"Completed")
        self.assertEqual(self.status(),"Under Maintenance")
        self.change(second,"Cancelled")
        db_json.load_db()
        history = life.get_status_history(self.key)
        self.assertEqual((self.status(),history[-1]["reason"]),("Under Maintenance","Separate inspection"))
        self.reject(service.AssetAssignmentConflict,service.assign_asset,self.key,self.assignment,"42")
