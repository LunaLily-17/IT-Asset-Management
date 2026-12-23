"""Helpers for the symbolic and concolic tests of the user search filters (#24)."""

import z3

from tj158.test.user_search import names


def search_paths(case, concolic):
    selector = z3.Int("selector")
    choices = [
        (dict(search="alex"), ["alex"]),
        (dict(search="nobody"), []),
        (dict(role="Employee"), ["alex", "franklin"]),
        (dict(role="Auditor"), ["rohit"]),
        (dict(active=False), []),
    ]
    case.trace = []
    pending = [0] if concolic else list(range(len(choices)))
    for index in pending if not concolic else range(len(choices)):
        solver = z3.Solver()
        solver.add(selector == index, selector >= 0, selector < len(choices))
        case.assertEqual(solver.check(), z3.sat)
        filters, expected = choices[index]
        case.assertEqual(names(case.find(**filters)), expected)
        case.trace.append(dict(selector=index, filters=filters, expected=expected))
