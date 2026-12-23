from wkpk1.test.licence import Licences, life


class Products(Licences):
    def test_matching_and_conflicts(self):
        record = self.add(licence_type="Site")
        self.add(product="Other")
        self.add(vendor="Other")
        self.install(product="Other")
        self.install(vendor="Other")
        key = self.install(vendor="VENDOR", product="editor")
        result = self.assess(record)
        self.assertEqual(result["installation_asset_ids"], [key])
        self.assertEqual(result["outcome"], "Compliant")
        self.add(vendor="vendor", product="EDITOR")
        conflict = self.assess(record)
        self.assertEqual(conflict["outcome"], "Inconclusive")
        self.assertIn("More than one", conflict["rationale"][0])
        self.assertEqual(life.get_assessment(result["assessment_id"]), result)


from datetime import timedelta
from models.asset_request import AssetAssignmentRequest
from wkpk1.test.blackbox.category_partition.frames import generated
from wkpk1.test.licence import TODAY, db_json, service


@generated(8,"licence")
class EntitlementFrames(Licences):
    def check_frame(self, frame):
        kind, terms = frame["Type"], frame["Terms"]
        seats = {"One":1,"Zero":0,"Unknown":None}[frame["Seats"]]
        expiry = TODAY - timedelta(days=1) if terms=="Expired" else TODAY
        licence = self.add(licence_type=kind,entitlements=seats,expiry_date=expiry)
        if terms=="Conflict":
            self.add(product="editor")
        group = frame["Installations"]
        users = {"Match":["E1"],"Other":[],"Same employee":["E1","E1"],
                 "Different employees":["E1","E2"],"Unassigned":[None]}[group]
        keys = []
        self.install(product="Different")
        for employee in users:
            key = self.install(vendor="VENDOR")
            keys.append(key)
            if employee:
                db_json.DB["employees"][employee]={"status":"Active"}
                service.assign_asset(key, AssetAssignmentRequest(employee_id=employee), "42")
        result = self.assess(licence)
        self.assertEqual(result["installation_asset_ids"],sorted(keys))
        self.assertEqual(db_json.load_db()["licence_assessments"][result["assessment_id"]],result)
        # Two installs for one employee use one per-user seat or two device seats.
        usage = len(set(users)) if kind=="Per User" else len(keys)
        if terms=="Conflict" or seats is None:
            expected = "Inconclusive"
        elif terms=="Expired" and keys:
            expected = "Non-Compliant"
        elif kind=="Per User" and None in users:
            expected = "Inconclusive"
        elif kind!="Site" and usage>seats:
            expected = "Non-Compliant"
        else:
            expected = "Compliant"
        self.assertEqual(result["outcome"],expected,frame)
