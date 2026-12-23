from datetime import datetime

from models.asset_lifecycle_schema import LifecycleTransitionRequest, StatusHistoryResponse
from wkpk1.test.lifecycle import AVAILABLE, HELD, Lifecycle, life
from wkpk1.test.maintenance import db_json, service
from wkpk1.test.retirement import DISPOSAL, request


class ManualChanges(Lifecycle):
    def test_round_trip_and_audit(self):
        for source, target, actor in [(AVAILABLE, HELD, 42), (HELD, AVAILABLE, 43)]:
            asset = self.move(target, "  Checked  ", actor)
            self.assertEqual(asset["status"], target)
            db = db_json.load_db()
            row = self.history()[-1]
            self.assertEqual(StatusHistoryResponse(**row).model_dump(), row)
            self.assertEqual(db["asset_status_history"][row["history_id"]], row)
            self.assertEqual(row["changed_at"], asset["updated_at"])
            self.assertIsNotNone(datetime.fromisoformat(row["changed_at"]).tzinfo)
            self.assertEqual((row["asset_id"], row["previous_status"], row["new_status"]),
                             (self.key, source, target))
            self.assertEqual((row["reason"], row["changed_by"], row["source"]),
                             ("Checked", str(actor), "lifecycle"))
            event, = [e for e in db["audit_logs"].values()
                      if e["event_type"] == "ASSET_STATUS_CHANGED" and e["new_status"] == target]
            self.assertEqual((event["asset_id"], event["previous_status"], event["performed_by"], event["reason"]),
                             (self.key, source, str(actor), "Checked"))
        self.assertEqual(len({row["history_id"] for row in self.history()}), 2)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            LifecycleTransitionRequest(new_status=HELD)
        for reason in (None, "", "  ", "\t"):
            self.reject(ValueError, self.move, HELD, reason)
        for actor in (None, " "):
            self.reject(PermissionError, self.move, HELD, actor=actor)
        self.reject(life.AssetNotFound, self.move, HELD, key="missing")
        self.reject(life.AssetNotFound, life.get_status_history, "missing")

    def test_workflow_owned_states(self):
        # Manual changes must not bypass the workflow that owns the current status.
        service.assign_asset(self.key, self.assignment, "42")
        for target in (AVAILABLE, HELD):
            self.reject(life.WorkflowConflict, self.move, target)
        life.record_return(self.key, None, "Good", None, "42")
        self.record()
        self.reject(life.WorkflowConflict, self.move, AVAILABLE)
        life.retire_or_dispose(self.key, request("Dispose", **DISPOSAL), "42")
        self.reject(life.WorkflowConflict, self.move, HELD)
        self.assertEqual([row["source"] for row in self.history()], ["return", "disposal", "disposal"])
