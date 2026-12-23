from inspect import getsource

from wkpk1.test.licence import Licences, TODAY, life


class Mutations(Licences):
    def mutate(self, function, old, new):
        source = getsource(function)
        self.assertIn(old, source)
        namespace = vars(life).copy()
        exec(source.replace(old, new), namespace)
        return namespace[function.__name__]

    def test_threshold_and_conflict(self):
        cases = [
            ("> entitlements", ">= entitlements", (5, 5, False, False), "Compliant"),
            ("> entitlements", "< entitlements", (5, 6, False, False), "Non-Compliant"),
            ("if conflicting:", "if not conflicting:", (5, 6, True, True), "Inconclusive"),
            ("expired and installations", "expired or installations", (5, 0, True, False), "Compliant"),
        ]
        for old, new, args, expected in cases:
            with self.subTest(replacement=new):
                mutant = self.mutate(life.evaluate_compliance, old, new)
                self.assertEqual(life.evaluate_compliance(*args)[0], expected)
                self.assertNotEqual(mutant(*args)[0], expected)

    def test_expiry_and_count(self):
        # One seat in use on expiry day tests equality at both limits.
        licence = self.add(expiry_date=TODAY, entitlements=1)
        self.install()
        self.assertEqual(self.assess(licence)["outcome"], "Compliant")
        for old, new in [("< today", "<= today"), ("len(installs)", "len(installs) + 1")]:
            mutant = self.mutate(life.run_compliance_check, old, new)
            result = mutant(licence["licence_id"], "43", TODAY)
            self.assertEqual(result["outcome"], "Non-Compliant")
