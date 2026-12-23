from wkpk1.test.maintenance import Maintenance, db_json, life


class History(Maintenance):
    def test_sorted_snapshots(self):
        self.assertEqual(life.get_maintenance_history(self.key), [])
        late = self.add(start_date="2025-03-01")
        self.assertEqual(life.get_maintenance_history(self.key), [late])
        self.add(key=self.other)
        early = self.add()
        same_day = self.add()
        history = life.get_maintenance_history(self.key)
        self.assertEqual(history, [early, same_day, late])
        history[0]["notes"].append("mutated")
        self.assertEqual(life.get_maintenance_history(self.key)[0]["notes"], [])

    def test_last_active_record_controls_release(self):
        # Only the first start and last closure should change availability.
        self.add("In Progress", key=self.other)
        first = self.add("In Progress")
        second = self.add("In Progress")
        self.add()
        self.change(first, "Completed")
        self.assertEqual(self.status(), "Under Maintenance")
        self.change(second, "Cancelled")
        self.assertEqual(self.status(), "Available")
        changes = [r["new_status"] for r in db_json.DB["asset_status_history"].values()
                   if r["asset_id"] == self.key]
        self.assertEqual(changes, ["Under Maintenance", "Available"])
