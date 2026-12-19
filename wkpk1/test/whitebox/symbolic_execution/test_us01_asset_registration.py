"""#2 Boolean abstraction of the three paths in validate_hardware."""

import z3
from wkpk1.test.registration import Registration, HW, INVALID, OK

NAMES = "serial alternate physical manufacturer model"


def concrete(bits):
    s, a, p, m, d = bits
    return dict(
        HW,
        serial_number="S" if s else None,
        unique_identifier="A" if a else None,
        asset_type="Laptop" if p else "Virtual Machine",
        manufacturer="Maker" if m else None,
        model="Model" if d else None,
    )


class Symbolic(Registration):
    def test_se_001_validate_and_persist(self):
        """US01-SE-001 #2 symbolic validate_hardware • solve accepting and rejecting guards and replay each against a fresh database."""
        s, a, p, m, d = variables = z3.Bools(NAMES)
        identifier = z3.Or(s, a)
        details = z3.And(m, d)
        paths = [
            (z3.Not(identifier), INVALID),
            (z3.And(identifier, p, z3.Not(details)), INVALID),
            (z3.And(identifier, p, details), OK),
            (z3.And(identifier, z3.Not(p)), OK),
        ]
        self.trace = []
        for number, (condition, expected) in enumerate(paths, 1):
            solver = z3.Solver()
            solver.add(condition)
            self.assertEqual(solver.check(), z3.sat)
            model = solver.model()
            bits = [
                z3.is_true(model.eval(var, model_completion=True)) for var in variables
            ]
            data = concrete(bits)
            from wkpk1.test.registration import db_json

            db_json.DB.clear()
            db_json.DB.update(db_json._empty_db())
            db_json.save_db()
            self.check_registration(data, expected)
            self.trace.append(
                dict(
                    path=number,
                    condition=str(condition),
                    result=str(solver.check()),
                    inputs=data,
                    expected=expected,
                    observed=self.actual,
                )
            )
        solver = z3.Solver()
        solver.add(z3.Not(z3.Or(*[guard for guard, _ in paths])))
        self.assertEqual(solver.check(), z3.unsat)
        self.trace.append(
            dict(condition="outside all four model paths", result=str(solver.check()))
        )

    def test_se_002_menu_paths(self):
        """US01-SE-002 #2 symbolic run • one prior asset, solve both dispatch paths, duplicate, retry and save faults, check disk."""
        from wkpk1.test.whitebox.registration_paths import FLAGS, replay, solve

        software, duplicate, collision, failure = FLAGS
        self.trace = []
        for category in (software, z3.Not(software)):
            paths = [[category, duplicate]]
            for retry in (collision, z3.Not(collision)):
                for error in (failure, z3.Not(failure)):
                    paths.append([category, z3.Not(duplicate), retry, error])
            for path in paths:
                status, values = solve(path)
                self.assertEqual(status, "sat")
                actual, observed, expected = replay(self, values)
                self.assertEqual(list(map(str, actual)), list(map(str, path)))
                self.trace.append(
                    dict(
                        path=len(self.trace) + 1,
                        condition=list(map(str, path)),
                        result=status,
                        inputs=values,
                        expected=expected,
                        observed=observed,
                    )
                )

    def test_se_003_helper_contracts(self):
        """US01-SE-003 #2 symbolic_execution • six bounded contracts, one isolated store per solution, verify all feasible outcome signatures."""
        from wkpk1.test.whitebox.helper_paths import explore

        explore(self, concolic=False)


import unittest


class GuardTree(unittest.TestCase):
    def test_observed_guard_tree(self):
        from wkpk1.test.whitebox.paths import explore

        explore(self, 2, "symbolic_execution")
