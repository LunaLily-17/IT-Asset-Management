from unittest import TestCase

from z3 import Ints, Solver, sat

from wkpk1.test.lifecycle import PERMITTED, STATES, life


class ConcolicLookup(TestCase):
    def test_lookup_and_membership(self):
        source, target = Ints("source target")
        pending = [(0, 1)]
        seen = set()
        while pending:
            i, j = pending.pop()
            current, new = STATES[i], STATES[j]
            actual = life.is_transition_allowed(current, new)
            self.assertEqual(actual, (current, new) in PERMITTED)
            path = []
            for index, state in enumerate(STATES[:-1]):
                path.append((source == index, current == state))
                if current == state:
                    break
            if i in (0, 1):
                path.append((target == 1 - i, actual))
            # Two sources allow both outcomes. The other four can only reject.
            signature = (current, actual)
            if signature in seen:
                continue
            seen.add(signature)
            solver = Solver()
            solver.add(source >= 0, source < len(STATES), target >= 0, target < len(STATES))
            for predicate, taken in path:
                solver.push()
                solver.add(predicate != taken)
                if solver.check() == sat:
                    model = solver.model()
                    pending.append((model[source].as_long(), model[target].as_long()))
                solver.pop()
                solver.add(predicate == taken)
        self.assertEqual(len(seen), 8)


import unittest


class GuardTree(unittest.TestCase):
    def test_observed_guard_tree(self):
        from wkpk1.test.whitebox.paths import explore

        explore(self, 10, "concolic_testing")
