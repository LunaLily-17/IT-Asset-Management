from models.asset_request import AssetAssignmentRequest
from wkpk1.test.registration import SW, SoftwareRegistrationRequest, db_json, service
from wkpk1.test.retirement import DISPOSAL, Retirement, life, request


class Partitions(Retirement):
    def test_software(self):
        key = service.register_asset(SoftwareRegistrationRequest(**SW), "2")["asset_id"]
        life.retire_or_dispose(key, request(), "42")
        self.assertEqual(service.get_asset(key)["status"], "Retired")
        self.assertEqual(life.get_disposal_records(self.key), [])

    def test_unknown(self):
        with self.assertRaises(life.AssetNotFound):
            life.retire_or_dispose("unknown", request(), "42")
        with self.assertRaises(life.AssetNotFound):
            life.get_disposal_records("unknown")

    def test_assignment(self):
        db_json.DB["employees"]["E1"] = {"status": "Active"}
        service.assign_asset(self.key, AssetAssignmentRequest(employee_id="E1"), "2")
        with self.assertRaisesRegex(life.WorkflowConflict, "assignment"):
            self.record()

    def test_unavailable(self):
        # Both states block reassignment, but disposal can still follow retirement.
        db_json.DB["employees"]["E1"] = {"status": "Active"}
        for action, fields in [("Retire", {}), ("Dispose", DISPOSAL)]:
            self.record(action=action, **fields)
            with self.assertRaises(service.AssetAssignmentConflict):
                service.assign_asset(self.key, AssetAssignmentRequest(employee_id="E1"), "2")
            with self.assertRaises(life.WorkflowConflict):
                self.record()

    def test_invalid_inputs(self):
        for fields in (dict(reason=""), dict(reason="  "), dict(effective_date="2023-02-29"),
                       dict(effective_date="bad"), dict(evidence_references=[" "]),
                       dict(disposal_method="Lost"), dict(action="Delete")):
            with self.assertRaises(ValueError):
                request(**fields)
        self.assertEqual(request(effective_date="2099-01-01").effective_date.year, 2099)
