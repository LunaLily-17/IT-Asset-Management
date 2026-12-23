from unittest import TestCase

import z3

from services.asset_lifecycle_service import WorkflowConflict, check_disposal_allowed


def replay(model, symbols):
    assigned, disposed, retired, retire, maintenance = [
        z3.is_true(model.eval(bit, model_completion=True)) for bit in symbols
    ]
    status = "Disposed" if disposed else "Retired" if retired else "Available"
    try:
        check_disposal_allowed(status, "Retire" if retire else "Dispose", assigned, maintenance)
    except WorkflowConflict as error:
        return str(error)
    return "allowed"


class Symbolic(TestCase):
    def test_first_matching_guard(self):
        # Exclude earlier guards so each replay reaches its intended rejection.
        bits = z3.Bools("assigned disposed retired retire maintenance")
        assigned, disposed, retired, retire, maintenance = bits
        solver = z3.Solver()
        solver.add(z3.Not(z3.And(disposed, retired)))
        for guard, message in [(assigned, "assignment"), (disposed, "already disposed"),
                               (z3.And(retired, retire), "already retired"),
                               (maintenance, "maintenance"), (z3.BoolVal(True), "allowed")]:
            self.assertEqual(solver.check(guard), z3.sat)
            self.assertIn(message, replay(solver.model(), bits))
            solver.add(z3.Not(guard))


import unittest


class GuardTree(unittest.TestCase):
    def test_observed_guard_tree(self):
        from wkpk1.test.whitebox.paths import explore

        explore(self, 3, "symbolic_execution")
