from wkpk1.test.licence import Licences, life
from wkpk1.test.retirement import DISPOSAL, request


class Installations(Licences):
    def test_installation_snapshots(self):
        # Retirement and disposal shrink the next count without changing old snapshots.
        licence = self.add(licence_type="Per User")
        self.assertEqual(self.assess(licence)["installation_asset_ids"], [])
        keys = []
        for version in ("1", "2", "3", "4"):
            keys.append(self.install(version=version))
            snapshot = self.assess(licence)
            self.assertEqual(snapshot["installation_asset_ids"], sorted(keys))
            self.assertEqual(snapshot["installations"], len(keys))
        life.retire_or_dispose(keys[0], request(), "42")
        life.retire_or_dispose(keys[1], request("Dispose", **DISPOSAL), "42")
        current = self.assess(licence)
        self.assertEqual(current["installation_asset_ids"], sorted(keys[2:]))
        self.assertEqual(current["installations"], 2)
        self.assertEqual(life.get_assessment(snapshot["assessment_id"]), snapshot)
