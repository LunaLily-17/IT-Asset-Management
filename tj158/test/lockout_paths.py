"""Helpers for the symbolic and concolic tests of login lockout, using Z3.
They also record which lines run inside a function."""

import json
import os
import sys
from contextlib import contextmanager
from pathlib import Path

from z3 import Not, Solver, sat, unsat


def evidence(story, technique, rows):
    # Only saves results if SYSADMIN_EVIDENCE names a folder, so normal test runs write nothing.
    folder = os.getenv("SYSADMIN_EVIDENCE")
    if folder:
        path = Path(folder) / f"{story}-{technique}.json"
        path.write_text(json.dumps({technique: rows}, indent=2) + "\n")


def solve_counts(bounds, leaves, replay):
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
    """Record the lines that run inside one real function (needs Python 3.12 or newer)."""
    lines = []
    monitor = sys.monitoring
    slot = next(i for i in range(6) if monitor.get_tool(i) is None)
    monitor.use_tool_id(slot, "lockout")

    def on_line(code, line):
        lines.append(line)

    monitor.register_callback(slot, monitor.events.LINE, on_line)
    monitor.set_local_events(slot, function.__code__, monitor.events.LINE)
    try:
        yield lines
    finally:
        monitor.set_local_events(slot, function.__code__, 0)
        monitor.register_callback(slot, monitor.events.LINE, None)
        monitor.free_tool_id(slot)


def explore(function, variable, seed, bounds, guards, execute):
    """Start with one input and run it. Then flip each if-check that was seen and ask Z3 for an input that goes the other way."""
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
                "prefix": [str(condition) for condition in prefix + [Not(observed)]],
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
                "trace": [str(condition) for condition in prefix],
                "observed": outcome,
                "flips": flips,
            }
        )
    return traces
