from z3 import And, Int, Solver, sat

from wkpk1.test.asset_update import Update, life


class SymbolicLimits(Update):
    def test_length_and_cost_regions(self):
        # Solve all four validity combinations, including the case where both fields fail.
        length, cents = Int("length"), Int("cents")
        valid_text = And(length >= 1, length <= 150)
        valid_cost = cents >= 0
        for text_ok in (False, True):
            for cost_ok in (False, True):
                solver = Solver()
                solver.add(length >= 0, valid_text == text_ok, valid_cost == cost_ok)
                self.assertEqual(solver.check(), sat)
                model = solver.model()
                edits = {"title": "x" * model[length].as_long(), "cost": model[cents].as_long() / 100}
                if text_ok and cost_ok:
                    result = life.update_asset(self.hw, edits, "42")
                    self.assertEqual((result["title"], result["cost"]), (edits["title"], edits["cost"]))
                else:
                    self.reject(self.hw, edits)


import unittest


class GuardTree(unittest.TestCase):
    def test_observed_guard_tree(self):
        from wkpk1.test.whitebox.paths import explore

        explore(self, 7, "symbolic_execution")
