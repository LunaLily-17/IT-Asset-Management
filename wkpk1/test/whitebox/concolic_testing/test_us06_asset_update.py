from z3 import Bool, Solver, is_true, sat

from wkpk1.test.asset_update import Update, life


class ConcolicEdits(Update):
    def test_physical_fields(self):
        symbols = [Bool(name) for name in ("has_manufacturer", "has_model")]
        pending = [(True, True)]
        seen = set()
        while pending:
            values = pending.pop()
            # A missing manufacturer ends the path before the model check.
            path = values if values[0] else values[:1]
            if path in seen:
                continue
            seen.add(path)
            edits = {"manufacturer": "HP" if values[0] else None, "model": "Pro" if values[1] else None}
            if all(path):
                result = life.update_asset(self.hw, edits, "42")
                self.assertEqual((result["manufacturer"], result["model"]), ("HP", "Pro"))
            else:
                with self.assertRaisesRegex(ValueError, "manufacturer" if not path[0] else "model"):
                    life.update_asset(self.hw, edits, "42")

            solver = Solver()
            for symbol, outcome in zip(symbols, path):
                solver.push()
                solver.add(symbol != outcome)
                if solver.check() == sat:
                    pending.append(tuple(is_true(solver.model().eval(s, model_completion=True)) for s in symbols))
                solver.pop()
                solver.add(symbol == outcome)
        self.assertEqual(seen, {(False,), (True, False), (True, True)})


import unittest


class GuardTree(unittest.TestCase):
    def test_observed_guard_tree(self):
        from wkpk1.test.whitebox.paths import explore

        explore(self, 7, "concolic_testing")
