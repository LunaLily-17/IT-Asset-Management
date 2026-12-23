from random import Random

from wkpk1.test.asset_update import Update, life, service


class RandomEdits(Update):
    def test_partial_updates(self):
        # Overlay only the sampled fields on the original to detect changes to omitted fields.
        rng = Random(7)
        for i in range(40):
            key = rng.choice([self.hw, self.sw, self.vm])
            before = service.get_asset(key)
            edits = {k: str(i) for k in rng.sample(["title", "supplier", "location"], rng.randint(1, 3))}
            result = life.update_asset(key, edits, "42")
            self.assertEqual(result, before | edits | {"updated_at": result["updated_at"]})
