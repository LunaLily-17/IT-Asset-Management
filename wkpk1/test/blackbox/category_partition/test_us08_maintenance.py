from wkpk1.test.maintenance import Maintenance, START


class Categories(Maintenance):
    def test_type_by_creation_state(self):
        for kind in ("Preventive", "Repair", "Upgrade", "Inspection"):
            for status in ("Scheduled", "In Progress", "Completed"):
                end = START if status == "Completed" else None
                record = self.add(status, maintenance_type=kind, completion_date=end)
                self.assertEqual((record["maintenance_type"], record["status"]), (kind, status))
                if status == "In Progress":
                    self.change(record, "Cancelled")
                self.assertEqual(self.status(), "Available")
