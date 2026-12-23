from unittest import TestCase

from wkpk1.test.retirement import DISPOSAL, request


class Policy(TestCase):
    def test_disposal_fields(self):
        for missing in DISPOSAL:
            fields = DISPOSAL.copy()
            del fields[missing]
            with self.assertRaisesRegex(ValueError, missing.split("_")[0]):
                request("Dispose", **fields)
        self.assertEqual(request("Dispose", **DISPOSAL).approval_reference, "A1")
        self.assertIsNone(request().approval_reference)


from models.asset_request import AssetAssignmentRequest
from wkpk1.test.blackbox.category_partition.frames import generated
from wkpk1.test.retirement import Retirement, life, service
from database import db_json


@generated(3, "disposal")
class DisposalFrames(Retirement):
    def check_frame(self, frame):
        # Singleton [error] frames inherit valid disposal defaults.
        if "Action" not in frame:
            fields = DISPOSAL.copy()
            field = {"Approval":"approval_reference", "Method":"disposal_method",
                     "Evidence":"evidence_references"}[next(iter(frame))]
            del fields[field]
            with self.assertRaisesRegex(ValueError, "at least one evidence reference" if field == "evidence_references" else field):
                request("Dispose", **fields)
            self.assertFalse(db_json.load_db()["asset_retirements"])
            return
        state = frame["Eligibility"]
        if state == "Assigned":
            db_json.DB["employees"]["E1"] = {"status":"Active"}
            service.assign_asset(self.key, AssetAssignmentRequest(employee_id="E1"), "42")
        elif state == "Scheduled":
            from wkpk1.test.maintenance import create
            life.add_maintenance(self.key, create(), "42")
        elif state == "Retired":
            self.record()
        elif state == "Disposed":
            self.record(action="Dispose", **DISPOSAL)
        action = frame["Action"]
        before = db_json.DB_FILE_PATH.read_bytes()
        # A retired asset can still be disposed of, but cannot be retired twice.
        if state != "Free" and not (state == "Retired" and action == "Dispose"):
            with self.assertRaises(life.WorkflowConflict):
                self.record(action=action, **DISPOSAL)
            self.assertEqual(db_json.DB_FILE_PATH.read_bytes(), before)
        else:
            row = self.record(action=action, **DISPOSAL)
            saved = db_json.load_db()
            self.assertEqual(saved["asset_retirements"][row["retirement_id"]], row)
            self.assertEqual(row["approval_reference"], "A1")
            self.assertEqual(row["evidence_references"], ["C1"])
            self.assertEqual(service.get_asset(self.key)["status"], action + "d")
