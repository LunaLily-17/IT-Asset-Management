"""Helpers that create an account through the terminal, for the symbolic and concolic tests."""

from unittest.mock import patch
from uuid import UUID  # noqa: F401

import z3

from tj158.test.account_flows import CREATE, new_user_answers
from tj158.test.accounts import NEW_USER

FLAGS = z3.Bools("duplicate weak_password bad_email employee")


def solve(constraints):
    solver = z3.Solver()
    solver.add(*constraints)
    status = solver.check()
    if status != z3.sat:
        return str(status), None
    model = solver.model()
    return str(status), [z3.is_true(model.eval(v, model_completion=True)) for v in FLAGS]


def replay(case, values):
    """Create one account through the terminal with optional duplicate, weak password or bad email."""
    # Start each run from the five demo accounts only.
    case.repository.replace_all([u for u in case.repository.get_all() if u.user_id <= 5])
    duplicate, weak, bad_email, employee = values
    data = dict(NEW_USER)
    if duplicate:
        data.update(username="alex", email="alex2@example.com")
    if weak:
        data["password"] = "weakpass"
    if bad_email:
        data["email"] = "not-an-email"
    if not employee:
        # Non-employee roles skip the employee ID question.
        data.update(role="Auditor", employee_id="")
    before = len(case.users.list_users())
    text = case.admin(*CREATE, *new_user_answers(data))
    created = "Created user" in text
    observed = [duplicate, weak, bad_email, employee]
    predicates = [FLAGS[0] if duplicate else z3.Not(FLAGS[0])]
    if not duplicate:
        predicates.append(FLAGS[1] if weak else z3.Not(FLAGS[1]))
        if not weak:
            predicates.append(FLAGS[2] if bad_email else z3.Not(FLAGS[2]))
    expected = not (duplicate or weak or bad_email)
    case.assertEqual(created, expected, data)
    case.assertEqual(len(case.users.list_users()), before + (1 if expected else 0))
    return predicates, "created" if created else "rejected", "created" if expected else "rejected"
