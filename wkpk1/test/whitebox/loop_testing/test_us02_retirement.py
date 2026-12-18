from database import db_json
from wkpk1.test.retirement import Retirement, life


class Maintenance(Retirement):
    def test_open_records(self):
        rows = db_json.DB["maintenance_records"]
        rows["1"] = dict(asset_id="other", status="Scheduled")
        rows["2"] = dict(asset_id=self.key, status="Completed")
        for status in ("Scheduled", "In Progress"):
            db_json.DB["maintenance_records"]["3"] = dict(asset_id=self.key, status=status)
            with self.assertRaisesRegex(life.WorkflowConflict, "maintenance"):
                self.record()
        db_json.DB["maintenance_records"].pop("3")
        self.assertEqual(self.record()["action"], "Retire")
