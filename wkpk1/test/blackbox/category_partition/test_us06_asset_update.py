from wkpk1.test.asset_update import Update, life


class CategoryFields(Update):
    def test_field_compatibility(self):
        for key in (self.hw, self.vm, self.sw):
            for field, value in (("manufacturer", "A"), ("model", "M"),
                                 ("warranty_expiry", "2028-01-01"), ("version", "3")):
                edits = {"location": "New", field: value}
                if (key == self.sw) == (field == "version"):
                    self.assertEqual(life.update_asset(key, edits, "42")[field], value)
                else:
                    self.reject(key, edits)
