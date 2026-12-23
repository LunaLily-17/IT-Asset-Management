from unittest import TestCase

from z3 import And, Bools, Ints, Not, Solver, is_true, sat

from services.asset_lifecycle_service import evaluate_compliance


class SymbolicOutcomes(TestCase):
    def test_decision_regions(self):
        # Exclude each earlier rule so it cannot mask the next reason.
        count, seats = Ints("count seats")
        conflict, site, missing, expired = Bools("conflict site missing expired")
        overdue = And(expired, count > 0)
        limited = And(Not(site), Not(missing))
        regions = [
            (conflict, "Inconclusive", "More than one"),
            (And(site, overdue), "Non-Compliant", "Site licence has expired"),
            (And(site, Not(overdue)), "Compliant", "any number"),
            (And(Not(site), missing), "Inconclusive", "No entitlement"),
            (And(limited, overdue), "Non-Compliant", "has expired"),
            (And(limited, Not(overdue), count > seats), "Non-Compliant", "exceed"),
            (And(limited, Not(overdue), count <= seats), "Compliant", "within"),
        ]
        solver = Solver()
        solver.add(count >= 0, seats >= 0)
        for condition, outcome, reason in regions:
            solver.push()
            solver.add(condition)
            self.assertEqual(solver.check(), sat)
            model = solver.model()

            def value(expr):
                return model.eval(expr, model_completion=True)

            result, reasons = evaluate_compliance(
                None if is_true(value(missing)) else value(seats).as_long(),
                value(count).as_long(), is_true(value(expired)), is_true(value(conflict)),
                "Site" if is_true(value(site)) else "Per Device",
            )
            self.assertEqual(result, outcome)
            self.assertIn(reason, reasons[0])
            solver.pop()
            solver.add(Not(condition))


import unittest


class GuardTree(unittest.TestCase):
    def test_observed_guard_tree(self):
        from wkpk1.test.whitebox.paths import explore

        explore(self, 8, "symbolic_execution")
