from wkpk1.test.asset_update import Update, life


class Boundaries(Update):
    def test_text_lengths(self):
        for field in ("title", "location"):
            for size in (1, 149, 150):
                value = "a" * size
                self.assertEqual(life.update_asset(self.hw, {field: value}, "42")[field], value)
            self.reject(self.hw, {field: "a" * 151})

    def test_cost(self):
        self.reject(self.hw, {"cost": -0.01})
        for value in (0, 0.01):
            self.assertEqual(life.update_asset(self.sw, {"cost": value}, "42")["cost"], value)
