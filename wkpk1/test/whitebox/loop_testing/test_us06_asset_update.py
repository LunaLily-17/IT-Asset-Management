from wkpk1.test.asset_update import Update, life, service


class ChangeSet(Update):
    def test_zero_one_many_changes(self):
        before = service.get_asset(self.hw)
        self.assertEqual(life.update_asset(self.hw, {"title": "Laptop"}, "42"), before)
        self.assertEqual(self.events(), [])
        life.update_asset(self.hw, {"title": "Laptop", "location": "Lab"}, "42")
        self.assertEqual(self.events()[0]["changes"], {"location": {"old": "HQ", "new": "Lab"}})
        life.update_asset(self.hw, {"supplier": "Store", "cost": 0, "location": "Office"}, "42")
        self.assertEqual(set(self.events()[1]["changes"]), {"supplier", "cost", "location"})
