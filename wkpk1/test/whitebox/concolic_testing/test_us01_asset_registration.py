"""#2 DART prefix reversal adapted from terminal-only tests/concolic/mini_concolic.py."""

from collections import deque
from types import SimpleNamespace
import z3
from models.asset_request import HardwareRegistrationRequest
from wkpk1.test.registration import Registration
from wkpk1.test.whitebox.symbolic_execution.test_us01_asset_registration import (
    NAMES,
    concrete,
)


class Shadow:
    """Record only truth tests that the real validator actually evaluates."""

    def __init__(self, value, expression, path):
        self.value, self.expression, self.path = value, expression, path

    def __bool__(self):
        self.path.append(self.expression if self.value else z3.Not(self.expression))
        return self.value

    def __ne__(self, other):
        if other != "Virtual Machine":
            raise AssertionError("Type guard changed, update the domain")
        return self


def validate(obj):
    try:
        HardwareRegistrationRequest.validate_hardware(obj)
        return "accepted"
    except ValueError as error:
        return str(error)


class Concolic(Registration):
    def test_co_001_prefix_reversal(self):
        """US01-CO-001 #2 concolic validate_hardware • start all absent on VM, replay each solved prefix on real fields, require all nine short-circuit traces."""
        variables = z3.Bools(NAMES)
        work = deque([([False] * 5, "seed")])
        seen = set()
        self.trace = []
        while work:
            bits, origin = work.popleft()
            predicates = []
            shadows = [
                Shadow(bit, var, predicates) for bit, var in zip(bits, variables)
            ]
            obj = SimpleNamespace(
                **dict(
                    zip(
                        (
                            "serial_number",
                            "unique_identifier",
                            "asset_type",
                            "manufacturer",
                            "model",
                        ),
                        shadows,
                    )
                )
            )
            observed = validate(obj)
            data = concrete(bits)
            replay = validate(HardwareRegistrationRequest.model_construct(**data))
            self.assertEqual(observed, replay)
            s, a, p, m, d = bits
            self.assertEqual(replay == "accepted", (s or a) and (not p or (m and d)))
            signature = tuple(map(str, predicates))
            if signature in seen:
                continue
            seen.add(signature)
            record = dict(
                iteration=len(seen),
                origin=origin,
                inputs=data,
                trace=signature,
                observed=replay,
                flips=[],
            )
            self.trace.append(record)
            for i in reversed(range(len(predicates))):
                constraints = predicates[:i] + [z3.Not(predicates[i])]
                solver = z3.Solver()
                solver.add(*constraints)
                result = solver.check()
                flip = dict(
                    negated=str(predicates[i]),
                    constraints=list(map(str, constraints)),
                    result=str(result),
                )
                record["flips"].append(flip)
                if result == z3.sat:
                    model = solver.model()
                    new = [
                        z3.is_true(model.eval(v, model_completion=True))
                        for v in variables
                    ]
                    flip["solution"] = concrete(new)
                    work.append((new, f"{len(seen)} flip {i}"))
        self.assertEqual(len(seen), 9)

    def test_co_002_menu_prefixes(self):
        """US01-CO-002 #2 concolic run • start fresh hardware and observe dispatch, duplicate, UUID draws and storage outcomes, expect ten bounded traces."""
        from wkpk1.test.whitebox.registration_paths import replay, solve

        work = deque([([False] * 4, "seed")])
        seen = set()
        self.trace = []
        while work:
            values, origin = work.popleft()
            predicates, observed, expected = replay(self, values)
            signature = tuple(map(str, predicates))
            if signature in seen:
                continue
            seen.add(signature)
            record = dict(
                iteration=len(seen),
                origin=origin,
                inputs=values,
                trace=signature,
                expected=expected,
                observed=observed,
                flips=[],
            )
            self.trace.append(record)
            for i in reversed(range(len(predicates))):
                constraints = predicates[:i] + [z3.Not(predicates[i])]
                status, new = solve(constraints)
                record["flips"].append(
                    dict(
                        negated=str(predicates[i]),
                        constraints=list(map(str, constraints)),
                        result=status,
                        solution=new,
                    )
                )
                if new is not None:
                    work.append((new, f"{len(seen)} flip {i}"))
        self.assertEqual(len(seen), 10)

    def test_co_003_helper_contracts(self):
        """US01-CO-003 #2 concolic_testing • six bounded contracts, one isolated store per solution, verify all feasible outcome signatures."""
        from wkpk1.test.whitebox.helper_paths import explore

        explore(self, concolic=True)


import unittest


class GuardTree(unittest.TestCase):
    def test_observed_guard_tree(self):
        from wkpk1.test.whitebox.paths import explore

        explore(self, 2, "concolic_testing")
