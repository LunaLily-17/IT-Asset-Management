from wkpk1.test.licence import Licences, life


class Products(Licences):
    def test_matching_and_conflicts(self):
        record = self.add(licence_type="Site")
        self.add(product="Other")
        self.add(vendor="Other")
        self.install(product="Other")
        self.install(vendor="Other")
        key = self.install(vendor="VENDOR", product="editor")
        result = self.assess(record)
        self.assertEqual(result["installation_asset_ids"], [key])
        self.assertEqual(result["outcome"], "Compliant")
        self.add(vendor="vendor", product="EDITOR")
        conflict = self.assess(record)
        self.assertEqual(conflict["outcome"], "Inconclusive")
        self.assertIn("More than one", conflict["rationale"][0])
        self.assertEqual(life.get_assessment(result["assessment_id"]), result)
