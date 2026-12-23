from z3 import Bool, Solver, is_true, sat

from wkpk1.test.maintenance import Maintenance, life, service


class StartPaths(Maintenance):
    def test_start_and_availability(self):
        # Only unassigned assets reach the second guard for existing work.
        assigned, held = Bool("assigned"), Bool("held")
        pending = [(False, False)]
        seen = set()
        while pending:
            allocated, running = pending.pop()
            if (allocated, running) in seen:
                continue
            seen.add((allocated, running))
            if allocated:
                service.assign_asset(self.key, self.assignment, "42")
            other = self.add("In Progress") if running else None
            initial = self.status()
            path = [(assigned, initial == "Assigned")]
            if initial == "Assigned":
                self.reject(life.WorkflowConflict, self.add, "In Progress")
                self.assertEqual(self.status(), "Assigned")
                life.record_return(self.key, None, "Good", None, "42")
            else:
                path.append((held, initial == "Under Maintenance"))
                row = self.add("In Progress")
                self.assertEqual(self.status(), "Under Maintenance")
                self.change(row, "Completed")
                self.assertEqual(self.status(), initial)
                if other:
                    self.change(other, "Cancelled")

            solver = Solver()
            solver.add(~(assigned & held))
            for predicate, outcome in path:
                solver.push()
                solver.add(predicate != outcome)
                if solver.check() == sat:
                    pending.append(tuple(is_true(solver.model().eval(x, model_completion=True))
                                         for x in (assigned, held)))
                solver.pop()
                solver.add(predicate == outcome)
        self.assertEqual(seen, {(False, False), (False, True), (True, False)})


import unittest


class GuardTree(unittest.TestCase):
    def test_observed_guard_tree(self):
        from wkpk1.test.whitebox.paths import explore

        explore(self, 9, "concolic_testing")
