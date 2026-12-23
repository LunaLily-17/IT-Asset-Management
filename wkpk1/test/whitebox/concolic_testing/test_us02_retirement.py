from unittest import TestCase

import z3

from services.asset_lifecycle_service import WorkflowConflict, check_disposal_allowed


class Concolic(TestCase):
    def test_flip_executed_guards(self):
        # Flip one observed guard at a time. Several paths share the same outcome.
        status, action, assigned, maintenance = z3.Ints("status action assigned maintenance")
        solver = z3.Solver()
        for value, limit in zip((status, action, assigned, maintenance), (2, 1, 1, 1)):
            solver.add(value >= 0, value <= limit)
        pending = [()]
        seen = set()
        outcomes = set()
        while pending:
            if solver.check(*pending.pop()) != z3.sat:
                continue
            model = solver.model()
            path = []

            class Value:
                def __init__(self, symbol, labels):
                    self.symbol = symbol
                    self.labels = labels

                def __eq__(self, other):
                    condition = self.symbol == self.labels.index(other)
                    taken = z3.is_true(model.eval(condition))
                    path.append(condition if taken else z3.Not(condition))
                    return taken

                def __bool__(self):
                    return self == True

            try:
                check_disposal_allowed(Value(status, ["Available", "Retired", "Disposed"]),
                                       Value(action, ["Retire", "Dispose"]),
                                       Value(assigned, [False, True]), Value(maintenance, [False, True]))
                outcomes.add("allowed")
            except WorkflowConflict as error:
                outcomes.add(str(error))
            if tuple(path) not in seen:
                seen.add(tuple(path))
                pending.extend(path[:i] + [z3.Not(term)] for i, term in enumerate(path))
        self.assertEqual(len(outcomes), 5)
        self.assertEqual(len(seen), 7)


import unittest


class GuardTree(unittest.TestCase):
    def test_observed_guard_tree(self):
        from wkpk1.test.whitebox.paths import explore

        explore(self, 3, "concolic_testing")
