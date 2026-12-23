from database import db_json
from wkpk1.test.retirement import Retirement, life


class Maintenance(Retirement):
    def test_open_records(self):
        # Only the last row has open work for this asset. Removing it allows retirement.
        rows = db_json.DB["maintenance_records"]
        rows["1"] = dict(asset_id="other", status="Scheduled")
        rows["2"] = dict(asset_id=self.key, status="Completed")
        for status in ("Scheduled", "In Progress"):
            db_json.DB["maintenance_records"]["3"] = dict(asset_id=self.key, status=status)
            with self.assertRaisesRegex(life.WorkflowConflict, "maintenance"):
                self.record()
        db_json.DB["maintenance_records"].pop("3")
        self.assertEqual(self.record()["action"], "Retire")


    def test_empty_unrelated_and_closed_custody(self):
        from wkpk1.test.retirement import service
        rows = db_json.DB["asset_assignments"]
        self.assertIsNone(service.find_active_assignment(self.key))
        for index in range(4):
            rows[str(index)] = {"asset_id":self.key if index % 2 else "other",
                                "status":"Returned" if index % 2 else "Active"}
            self.assertIsNone(service.find_active_assignment(self.key))
        self.assertEqual(service.list_assets("Software"), [])
        self.assertEqual(service.list_assets("Hardware")[0]["asset_id"], self.key)
        self.assertEqual(self.record()["action"],"Retire")
