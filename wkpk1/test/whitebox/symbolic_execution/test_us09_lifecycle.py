from unittest import TestCase

from z3 import And, Ints, Or, Solver, sat

from wkpk1.test.lifecycle import STATES, life


class SymbolicPairs(TestCase):
    def test_permitted_and_rejected_pairs(self):
        # Of 36 ordered pairs, only the two opposite manual moves are legal.
        source, target = Ints("source target")
        allowed = Or(And(source == 0, target == 1), And(source == 1, target == 0))
        for expected, total in [(True, 2), (False, 34)]:
            solver = Solver()
            solver.add(source >= 0, source < len(STATES), target >= 0, target < len(STATES))
            solver.add(allowed == expected)
            count = 0
            while solver.check() == sat:
                model = solver.model()
                i, j = model[source].as_long(), model[target].as_long()
                self.assertEqual(life.is_transition_allowed(STATES[i], STATES[j]), expected)
                solver.add(Or(source != i, target != j))
                count += 1
            self.assertEqual(count, total)


import unittest


class GuardTree(unittest.TestCase):
    def test_observed_guard_tree(self):
        from wkpk1.test.whitebox.paths import explore

        explore(self, 10, "symbolic_execution")
