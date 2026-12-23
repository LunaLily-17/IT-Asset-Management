from datetime import datetime
from hashlib import sha256

from models.asset_lifecycle_schema import ComplianceAssessmentResponse
from wkpk1.test.licence import FIELDS, TYPES, LicenceCreateRequest, Licences, db_json, life


class Records(Licences):
    def test_registration(self):
        for kind in TYPES:
            record = self.add(licence_type=kind, product=kind, purchase_reference="PO-1")
            self.assertEqual(record["purchase_reference"], "PO-1")
            self.assertEqual(record["licence_type"], kind)
            self.assertEqual(life.get_licence(record["licence_id"]), record)
        self.assertEqual(len(life.list_licences()), 4)

    def test_invalid_fields(self):
        for field in ("vendor", "product"):
            with self.assertRaises(ValueError):
                LicenceCreateRequest(**{k: v for k, v in FIELDS.items() if k != field})
            for text in ("", "   "):
                with self.assertRaises(ValueError):
                    self.add(**{field: text})
        for fields in (dict(licence_type="Trial"), dict(expiry_date="2025-02-29"), dict(licence_key="  ")):
            with self.assertRaises(ValueError):
                self.add(**fields)
        self.assertEqual(life.list_licences(), [])

    def test_key_privacy(self):
        key = "sample-private-1234"
        digest = sha256(key.encode()).hexdigest()
        request = LicenceCreateRequest(**FIELDS, licence_key=key)
        self.assertNotIn(key, repr(request))
        self.assertNotIn(key, request.model_dump_json())
        record = life.create_licence(request, "42")
        assessment = self.assess(record)
        self.assertNotIn(key, db_json.DB_FILE_PATH.read_text())
        db = db_json.load_db()
        self.assertEqual(db["software_licences"][record["licence_id"]]["licence_key_hash"], digest)
        self.assertEqual(record["licence_key_masked"], "****-1234")
        for output in (record, life.get_licence(record["licence_id"]), life.list_licences(),
                       assessment, life.get_assessment(assessment["assessment_id"]), db["audit_logs"]):
            self.assertNotIn(key, str(output))
            self.assertNotIn(digest, str(output))
            self.assertNotIn("licence_key_hash", str(output))

    def test_history_and_audit(self):
        record = self.add(entitlements=0)
        before = self.assess(record)
        key = self.install()
        after = self.assess(record)
        self.assertNotEqual(before["assessment_id"], after["assessment_id"])
        self.assertEqual(before["outcome"], "Compliant")
        self.assertEqual(after["installation_asset_ids"], [key])
        self.assertEqual(after["rationale"], ["1 installations exceed 0 entitlements"])
        self.assertEqual(after["assessed_by"], "43")
        self.assertIsNotNone(datetime.fromisoformat(after["assessed_at"]).tzinfo)
        self.assertEqual(ComplianceAssessmentResponse(**after).model_dump(), after)
        db = db_json.load_db()
        self.assertEqual(life.get_assessment(before["assessment_id"]), before)
        self.assertEqual(life.get_assessment(after["assessment_id"]), after)
        events = [e for e in db["audit_logs"].values() if e.get("licence_id") == record["licence_id"]]
        self.assertEqual([(e["event_type"], e["performed_by"]) for e in events],
                         [("LICENCE_RECORDED", "42"), ("LICENCE_ASSESSED", "43"), ("LICENCE_ASSESSED", "43")])
        self.assertEqual(events[-1]["assessment_id"], after["assessment_id"])
        self.assertEqual(events[-1]["outcome"], "Non-Compliant")


from models.asset_request import AssetAssignmentRequest
from wkpk1.test.licence import service


class Attribution(Licences):
    def test_two_installs_one_employee(self):
        self.check_seats("Per User", ["E1", "E1"], "Compliant")

    def test_two_installs_two_employees(self):
        self.check_seats("Per User", ["E1", "E2"], "Non-Compliant")

    def test_unattributed_installation(self):
        self.check_seats("Per User", [None], "Inconclusive")

    def test_devices_do_not_share_a_user_entitlement(self):
        self.check_seats("Per Device", ["E1", "E1"], "Non-Compliant")

    def check_seats(self, kind, users, expected):
        # Fix capacity at one seat to distinguish user counts from device counts.
        licence = self.add(licence_type=kind, entitlements=1)
        installed = []
        for employee in users:
            key = self.install()
            installed.append(key)
            if employee:
                db_json.DB["employees"][employee] = {"status":"Active"}
                service.assign_asset(key, AssetAssignmentRequest(employee_id=employee), "42")
        result = self.assess(licence)
        snapshot = db_json.load_db()["licence_assessments"][result["assessment_id"]]
        self.assertEqual(snapshot, result)
        self.assertEqual(snapshot["installation_asset_ids"], sorted(installed))
        self.assertEqual(snapshot["outcome"], expected)
