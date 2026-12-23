from datetime import timedelta

from wkpk1.test.licence import Licences, TODAY, life


class Boundaries(Licences):
    def test_lengths(self):
        for field, limit in (("vendor", 150), ("product", 150), ("licence_key", 200)):
            for size in (limit - 1, limit):
                record = self.add(**{field: "a" * size})
                if field == "licence_key":
                    self.assertEqual(record["licence_key_masked"], "****-aaaa")
                else:
                    self.assertEqual(len(record[field]), size)
            with self.assertRaises(ValueError):
                self.add(**{field: "a" * (limit + 1)})

    def test_mask(self):
        self.assertIsNone(life.mask_licence_key(None))
        self.assertEqual(life.mask_licence_key("12345678"), "****")
        self.assertEqual(life.mask_licence_key("123456789"), "****-6789")

    def test_seats(self):
        # Zero is valid capacity. With five seats, the sixth installation is the first excess.
        with self.assertRaises(ValueError):
            self.add(entitlements=-1)
        for seats in (0, 1):
            self.assertEqual(self.add(entitlements=seats)["entitlements"], seats)
        for count, outcome in [(0, "Compliant"), (4, "Compliant"), (5, "Compliant"), (6, "Non-Compliant")]:
            self.assertEqual(life.evaluate_compliance(5, count, False, False)[0], outcome)

    def test_expiry(self):
        # Today still counts as valid. Yesterday matters only once the product is installed.
        for offset in (-1, 0, 1):
            product = f"Editor {offset}"
            licence = self.add(product=product, expiry_date=TODAY + timedelta(days=offset))
            self.assertEqual(self.assess(licence)["outcome"], "Compliant")
            self.install(product=product)
            expected = "Non-Compliant" if offset == -1 else "Compliant"
            self.assertEqual(self.assess(licence)["outcome"], expected)
