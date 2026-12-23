"""Bounded guard trees. Observe branches by entry to the production if body."""

import ast
import inspect
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

import z3

from database import db_json
from services import asset_lifecycle_service as life, asset_service as assets
from wkpk1.test.registration import (
    HW,
    SW,
    HardwareRegistrationRequest,
    SoftwareRegistrationRequest,
)

held = "Under Maintenance"
available = "Available"


def scenario(issue, x, y):
    # Ordered first-match guards, followed by the fall-through oracle.
    if issue == 3:
        return (
            life.check_disposal_allowed,
            {
                "status": [available, "Disposed", "Retired"],
                "action": ["Retire", "Dispose"],
            },
            [x == 1, z3.And(y == 0, x == 2)],
            ["Asset is already disposed", "Asset is already retired", None],
            lambda a, b: life.check_disposal_allowed(a, b, False, False),
        )
    if issue == 7:
        return (
            life.update_asset,
            {"status": [available, "Disposed"], "field": ["location", "version"]},
            [x == 1, y == 1],
            ["Disposed assets cannot be edited", "ValueError", "Lab"],
            lambda a, b: life.update_asset("HW-1", {b: "Lab"}, "42")[b],
        )
    if issue == 8:
        return (
            life.evaluate_compliance,
            {"installations": [0, 1, 2], "expired": [False, True]},
            [z3.And(y == 1, x > 0), x > 1],
            ["Non-Compliant", "Non-Compliant", "Compliant"],
            lambda a, b: life.evaluate_compliance(1, a, b, False)[0],
        )
    if issue == 9:

        def start(a, b):
            asset = db_json.DB["hardware_assets"]["HW-1"]
            life._start_maintenance(db_json.DB, asset, "42", "2026-01-01")
            return asset["status"]

        return (
            life._start_maintenance,
            {"status": [available, "Assigned", held], "fixed": [None]},
            [x == 1, x != 2],
            ["Return the asset before starting in-progress maintenance", held, held],
            start,
        )
    if issue == 10:
        return (
            life.change_lifecycle_status,
            {"status": [available, held], "target": [held, available]},
            [x != y, x == 1],
            ["blocked", "active work", held],
            lambda a, b: life.change_lifecycle_status("HW-1", b, "Repair", "42")[
                "status"
            ],
        )
    if issue == 2:

        def register(a, b):
            request = [
                HardwareRegistrationRequest(**HW),
                SoftwareRegistrationRequest(**SW),
                None,
            ][a]
            return assets.register_asset(request, "42")["category"]

        return (
            assets.register_asset,
            {"request (HW, SW, unsupported)": [0, 1, 2], "fixed": [None]},
            [x == 0, x == 1],
            ["Hardware", "Software", "TypeError"],
            register,
        )
    return (
        assets.search_assets,
        {"asset_id": [None, "HW-1", "HW-2"], "category": [None, "Software"]},
        [x == 2, y == 1],
        [0, 0, 1],
        lambda a, b: assets.search_assets(asset_id=a, category=b)[1],
    )


def replay(issue, function, call, inputs, guards):
    db = db_json._empty_db()
    if issue != 2:
        db["hardware_assets"]["HW-1"] = dict(
            HW, asset_id="HW-1", status=inputs.get("status", available)
        )
    if issue == 10:
        db["maintenance_records"]["M"] = dict(asset_id="HW-1", status="In Progress")
    lines = []

    def trace(code, line):
        lines.append(line)

    with patch.object(db_json, "DB", db), patch.object(db_json, "save_db"):
        # Local line monitoring leaves coverage.py's trace function in place.
        monitor = sys.monitoring
        tool = next(i for i in range(6) if monitor.get_tool(i) is None)
        monitor.use_tool_id(tool, "guard observations")
        try:
            monitor.register_callback(tool, monitor.events.LINE, trace)
            monitor.set_local_events(tool, function.__code__, monitor.events.LINE)
            result = call(*inputs.values())
        except life.WorkflowConflict as error:
            result = str(error)
            if issue == 10:
                result = "active work" if "in-progress" in result else "blocked"
        except (TypeError, ValueError) as error:
            result = type(error).__name__
        finally:
            monitor.set_local_events(tool, function.__code__, 0)
            monitor.register_callback(tool, monitor.events.LINE, None)
            monitor.free_tool_id(tool)
    return result, [body in lines for line, body in guards if line in lines], lines


def explore(test, issue, mode):
    x, y = z3.Ints("x y")
    function, domain, conditions, outcomes, call = scenario(issue, x, y)
    source, base = inspect.getsourcelines(function)
    nodes = sorted(
        (
            node
            for node in ast.walk(ast.parse("".join(source)))
            if isinstance(node, ast.If)
        ),
        key=lambda n: n.lineno,
    )
    indices = {3: [1, 2], 7: [1, 2], 8: [4, 5], 10: [1, 2]}.get(issue, [0, 1])
    selected = [nodes[i] for i in indices]
    guards = [(base + n.lineno - 1, base + n.body[0].lineno - 1) for n in selected]
    tree = [
        dict(
            line=line,
            predicate=ast.unparse(node.test),
            model=str(condition),
            true=outcomes[i],
            false="next" if i == 0 else outcomes[-1],
        )
        for i, (node, (line, body), condition) in enumerate(
            zip(selected, guards, conditions)
        )
    ]
    solver = z3.Solver()
    for var, labels in zip((x, y), domain.values()):
        solver.add(var >= 0, var < len(labels))
    symbolic = mode == "symbolic_execution"
    pending = [([], "root" if symbolic else "seed")]
    seen = set()
    rows = []
    while pending:
        prefix, origin = pending.pop(0)
        if tuple(prefix) in seen:
            continue
        seen.add(tuple(prefix))
        terms = [guard == bit for guard, bit in zip(conditions, prefix)]
        if origin == "seed":
            terms.extend([x == 0, y == 0])
        status = solver.check(*terms)
        row = dict(
            origin=origin,
            prefix=prefix,
            constraints=list(map(str, terms)),
            status=str(status),
        )
        rows.append(row)
        if status == z3.unsat:
            continue
        if symbolic and len(prefix) < 2 and not any(prefix):
            pending.extend((prefix + [bit], "split") for bit in (True, False))
            continue
        model = solver.model()
        inputs = {
            k: labels[model[v].as_long()]
            for v, (k, labels) in zip((x, y), domain.items())
        }
        path = []
        for guard in conditions:
            path.append(z3.is_true(model.eval(guard)))
            if path[-1]:
                break
        expected = outcomes[path.index(True) if any(path) else -1]
        actual, observed, lines = replay(issue, function, call, inputs, guards)
        test.assertEqual(observed, path, inputs)
        test.assertEqual(actual, expected, inputs)
        row.update(
            inputs=inputs,
            expected=expected,
            observed=actual,
            decisions=observed,
            lines=lines,
        )
        if not symbolic:
            pending.extend(
                (observed[:i] + [not bit], f"reverse row {len(rows)} guard {i+1}")
                for i, bit in enumerate(observed)
            )
    # Can the seed take the opposite first branch without changing its inputs?
    seed_guard = z3.simplify(
        z3.substitute(conditions[0], (x, z3.IntVal(0)), (y, z3.IntVal(0)))
    )
    opposite = [x == 0, y == 0, conditions[0] != seed_guard]
    status = solver.check(*opposite)
    test.assertEqual(status, z3.unsat)
    rows.append(
        dict(
            origin="opposite first guard with fixed seed",
            constraints=list(map(str, opposite)),
            status=str(status),
        )
    )
    test.assertGreaterEqual(
        len({tuple(r["decisions"]) for r in rows if "decisions" in r}), 2
    )
    rows.append(
        dict(
            origin="domain check",
            constraints=["x < 0"],
            status=str(solver.check(x < 0)),
        )
    )
    if folder := os.getenv("STORY_TRACE_DIR"):
        data = dict(
            function=function.__name__,
            domain=domain,
            variables="x,y index domain in order",
            tree=tree,
            runs=rows,
        )
        Path(folder, mode + ("_guards.json" if issue == 2 else ".json")).write_text(
            json.dumps(data, indent=2) + "\n"
        )
