from wkpk1.test.asset_update import Update, life


class Requirements(Update):
    def test_hardware_requirements(self):
        # Only a VM permits clearing these fields. Software excludes them entirely.
        for field in ("manufacturer", "model"):
            self.reject(self.hw, {field: None})
            life.update_asset(self.vm, {field: "Temporary"}, "42")
            self.assertIsNone(life.update_asset(self.vm, {field: None}, "42")[field])
            self.reject(self.sw, {field: None})
        self.assertEqual(life.update_asset(self.hw, {"supplier": "A"}, "42")["model"], "Latitude")


    def test_physical_field_guard_stops_at_first_missing_value(self):
        for fields, message in [({"manufacturer":None,"model":None},"manufacturer"),
                                ({"manufacturer":"Maker","model":None},"model")]:
            with self.assertRaisesRegex(ValueError,message):
                life.update_asset(self.hw, fields, "42")
        self.assertFalse(self.events())
