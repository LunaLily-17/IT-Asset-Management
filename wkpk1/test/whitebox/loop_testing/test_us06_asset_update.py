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


    def test_changed_and_unchanged_fields_in_one_edit(self):
        # Skip the unchanged title even when other fields in the same edit change.
        for count in (1,2,4):
            before = service.get_asset(self.hw)
            changes = {"title":before["title"], "location":f"Room {count}",
                       "supplier":f"Store {count}", "cost":count}
            subset = dict(list(changes.items())[:count])
            events = len(self.events())
            life.update_asset(self.hw, subset, "42")
            self.assertEqual(len(self.events()), events + int(count>1))
            if count>1:
                self.assertEqual(set(self.events()[-1]["changes"]),set(subset)-{"title"})
