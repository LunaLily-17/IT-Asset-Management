from unittest import TestCase

from z3 import Bool, Int, Solver, is_true, sat

from services.asset_lifecycle_service import evaluate_compliance


class ConcolicLimits(TestCase):
    def test_expiry_and_capacity_paths(self):
        count, expired = Int("count"), Bool("expired")
        pending = [(5, False)]
        seen = set()
        while pending:
            n, past = pending.pop()
            path = [(expired, past)]
            if past:
                path.append((count > 0, n > 0))
            # Expiry skips the capacity check only when installations exist.
            if not (past and n > 0):
                path.append((count > 5, n > 5))
            signature = tuple(outcome for _, outcome in path)
            if signature in seen:
                continue
            seen.add(signature)
            outcome, reasons = evaluate_compliance(5, n, past, False)
            reason = "expired" if past and n else "exceed" if n > 5 else "within"
            self.assertIn(reason, reasons[0])
            self.assertEqual(outcome, "Compliant" if reason == "within" else "Non-Compliant")

            solver = Solver()
            solver.add(count >= 0)
            for predicate, taken in path:
                solver.push()
                solver.add(predicate != taken)
                if solver.check() == sat:
                    model = solver.model()
                    pending.append((model.eval(count, model_completion=True).as_long(),
                                    is_true(model.eval(expired, model_completion=True))))
                solver.pop()
                solver.add(predicate == taken)
        self.assertEqual(seen, {(False, False), (False, True), (True, True), (True, False, False)})


import unittest


class GuardTree(unittest.TestCase):
    def test_observed_guard_tree(self):
        from wkpk1.test.whitebox.paths import explore

        explore(self, 8, "concolic_testing")
