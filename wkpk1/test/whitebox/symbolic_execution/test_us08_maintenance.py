from z3 import Bool, Not, Or, Solver, is_true, sat

from wkpk1.test.maintenance import Maintenance


class Availability(Maintenance):
    def test_release_models(self):
        # Block each solved pair to try both closure methods with and without other work.
        other_active, cancel = Bool("other_active"), Bool("cancel")
        release = Not(other_active)
        solver = Solver()
        seen = set()
        while solver.check() == sat:
            model = solver.model()
            other, cancelled = [is_true(model.eval(x, model_completion=True)) for x in (other_active, cancel)]
            seen.add((other, cancelled))
            row = self.add("In Progress")
            remaining = self.add("In Progress") if other else None
            self.change(row, "Cancelled" if cancelled else "Completed")
            expected = "Available" if is_true(model.eval(release)) else "Under Maintenance"
            self.assertEqual(self.status(), expected)
            if remaining:
                self.change(remaining, "Completed")
            solver.add(Or(other_active != other, cancel != cancelled))
        self.assertEqual(len(seen), 4)


import unittest


class GuardTree(unittest.TestCase):
    def test_observed_guard_tree(self):
        from wkpk1.test.whitebox.paths import explore

        explore(self, 9, "symbolic_execution")
