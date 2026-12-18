"""Bounded Z3 paths. Observe line events without replacing coverage.py's tracer."""

import json
import os
from pathlib import Path
import sys
from contextlib import contextmanager

from z3 import Not, Solver, sat, unsat


def evidence(issue, technique, rows):
    # The normal test runner never writes into the source tree.
    if folder := os.getenv("CUSTODY_EVIDENCE"):
        path = Path(folder) / f"{issue}-{technique}.json"
        path.write_text(json.dumps({technique: rows}, indent=2) + "\n")


def solve_dates(bounds, leaves, replay):
    results = []
    for name, conditions in leaves.items():
        solver = Solver()
        solver.add(*bounds, *conditions)
        answer = solver.check()
        entry = {
            "expected": name,
            "conditions": [str(c) for c in conditions],
            "result": str(answer),
        }
        if answer == sat:
            model = solver.model()
            entry["inputs"] = {v.name(): model[v].as_long() for v in model.decls()}
            entry["observed"] = replay(entry["inputs"])
            assert entry["observed"] == name
        else:
            assert answer == unsat and name.startswith("infeasible")
        results.append(entry)
    return results


@contextmanager
def observe(function):
    """Collect actual lines inside one production function (Python 3.12)."""
    lines = []
    monitor = sys.monitoring
    slot = next(i for i in range(6) if monitor.get_tool(i) is None)
    monitor.use_tool_id(slot, "custody")
    monitor.register_callback(slot, monitor.events.LINE, lambda code, line: lines.append(line))
    monitor.set_local_events(slot, function.__code__, monitor.events.LINE)
    try:
        yield lines
    finally:
        monitor.set_local_events(slot, function.__code__, 0)
        monitor.register_callback(slot, monitor.events.LINE, None)
        monitor.free_tool_id(slot)


def explore(function, variable, seed, bounds, guards, execute):
    """Reverse each observed prefix ending in a rejection guard."""
    pending = [("seed", seed)]
    visited = set()
    traces = []
    while pending:
        origin, value = pending.pop(0)
        if value in visited:
            continue
        visited.add(value)
        with observe(function) as lines:
            outcome = execute(value)
        prefix = []
        flips = []
        for decision, rejection, predicate in guards:
            assert decision in lines, (decision, lines)
            taken = rejection in lines
            observed = predicate if taken else Not(predicate)
            solver = Solver()
            solver.add(*bounds, *prefix, Not(observed))
            result = solver.check()
            flip = {
                "decision": decision,
                "prefix": list(map(str, prefix + [Not(observed)])),
                "negated": str(Not(observed)),
                "result": str(result),
            }
            if result == sat:
                alternative = solver.model().eval(variable).as_long()
                pending.append((f"{value} at line {decision}", alternative))
                flip["input"] = alternative
            flips.append(flip)
            prefix.append(observed)
            if taken:
                break
        check = Solver()
        check.add(variable == value, *bounds, *prefix)
        assert check.check() == sat
        traces.append(
            {
                "from": origin,
                "inputs": value,
                "lines": lines,
                "trace": list(map(str, prefix)),
                "observed": outcome,
                "flips": flips,
            }
        )
    return traces
