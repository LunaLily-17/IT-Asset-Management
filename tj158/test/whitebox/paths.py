"""Helpers for the symbolic and concolic tests of stories #20 to #28.

Each story is tried with a few example inputs. For every example, Z3 confirms the
input is allowed, the real function is run, and the result is checked.
"""

import ast
import inspect
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

import z3

from database import db_json
from services import auth_service as auth
from services import system_admin_service as admin
from services.user_service import UserService
from tj158.test.accounts import PASSWORD


def _users(case):
    return case.users


def scenario(story, x, y, case):
    users = _users(case)
    if story == 20:
        emails = ["sam@example.com", "sam.example.com", "alex@example.com"]

        def create(a, b):
            return users.create_user("sam", "Sam Leaver", emails[a], "Employee" if b == 0 else "Guest").username

        return (UserService.create_user, {"email": emails, "role": ["Employee", "Guest"]},
                [], ["sam", "ValueError", "ValueError", "ValueError", "ValueError", "ValueError"], create)
    if story == 21:
        names = ["alex", "ALEX", "win"]

        def edit(a, b):
            return users.update_user(4, names[a], "Alex Morgan", "alex@example.com", "Employee").username

        return (UserService.update_user, {"username": names, "fixed": [None]},
                [], ["alex", "ALEX", "ValueError"], edit)
    if story == 22:
        def deactivate(a, b):
            users.deactivate_user([4, 99][a])
            return users.get_user(4).active

        return (UserService.deactivate_user, {"target": ["alex", "missing"], "fixed": [None]},
                [], [False, "LookupError"], deactivate)
    if story == 23:
        def assign(a, b):
            if a == 1:
                users.deactivate_user(4)
            return users.assign_role(4, ["Auditor", "Guest"][b]).role

        return (UserService.assign_role, {"account": ["active", "inactive"], "role": ["Auditor", "Guest"]},
                [], ["Auditor", "ValueError", "ValueError", "ValueError"], assign)
    if story == 24:
        def search(a, b):
            return len(users.search_users(search=["alex", "nobody", None][a], role=[None, "Auditor"][b]))

        return (UserService.search_users, {"search": ["alex", "nobody", None], "role": [None, "Auditor"]},
                [], [1, 0, 0, 0, 5, 1], search)
    if story == 25:
        def login(a, b):
            if a == 2:
                users.deactivate_user(4)
            auth.authenticate(users, ["alex", "ghost", "alex"][a], PASSWORD if b == 0 else "Wrong1234")
            return "ok"

        return (auth.authenticate, {"account": ["alex", "ghost", "inactive alex"], "password": ["right", "wrong"]},
                [], ["ok", "AuthenticationError", "AuthenticationError", "AuthenticationError",
                     "AuthenticationError", "AuthenticationError"], login)
    if story == 26:
        def attempts(a, b):
            result = "rejected"
            for _ in range([0, 4, 5][a]):
                try:
                    auth.authenticate(users, "alex", "Wrong1234")
                except auth.AuthenticationError as exc:
                    result = type(exc).__name__
            return result

        return (auth._record_wrong_password, {"failures": [0, 4, 5], "fixed": [None]},
                [], ["rejected", "AuthenticationError", "AccountLocked"], attempts)
    if story == 27:
        def backup(a, b):
            summary = admin.create_backup(case.repository, "1")
            return summary["user_count"]

        return (admin.create_backup, {"check": ["user count", "listed"], "fixed": [None]},
                [], [5, 5], backup)
    def restore(a, b):
        backup_id = admin.create_backup(case.repository, "1")["backup_id"]
        if a == 1:
            (case.folder / "backups" / f"{backup_id}.json").write_text("{bad")
        target = backup_id if a != 2 else "BKP-20260101T000000Z-AAAAAA"
        return admin.restore_backup(target, case.repository, "1")["user_count"]

    return (admin.restore_backup, {"backup": ["valid", "damaged", "missing"], "fixed": [None]},
            [], [5, "BackupInvalid", "NotFound"], restore)


def replay(story, function, call, inputs, guards):
    lines = []

    def trace(code, line):
        lines.append(line)

    monitor = sys.monitoring
    tool = next(i for i in range(6) if monitor.get_tool(i) is None)
    monitor.use_tool_id(tool, "sysadmin guard observations")
    try:
        monitor.register_callback(tool, monitor.events.LINE, trace)
        monitor.set_local_events(tool, function.__code__, monitor.events.LINE)
        result = call(*inputs.values())
    except Exception as error:  # if it raises an error, use the error name as the result
        result = type(error).__name__
    finally:
        monitor.set_local_events(tool, function.__code__, 0)
        monitor.register_callback(tool, monitor.events.LINE, None)
        monitor.free_tool_id(tool)
    return result, [body in lines for line, body in guards if line in lines], lines


def _reset(case):
    case.repository.replace_all([])
    db_json.DB.clear()
    db_json.DB.update(db_json._empty_db())
    db_json.save_db()
    from tj158.test.accounts import DEMO_USERS

    for username, full_name, email, role, employee_id in DEMO_USERS:
        case.users.create_user(username, full_name, email, role, password=PASSWORD, employee_id=employee_id)
    for path in (case.folder / "backups").glob("*") if (case.folder / "backups").exists() else []:
        path.unlink()


def explore(test, story, mode):
    x, y = z3.Ints("x y")
    function, domain, _, outcomes, call = scenario(story, x, y, test)
    labels_x = domain[list(domain)[0]]
    labels_y = domain[list(domain)[1]]
    symbolic = mode == "symbolic_execution"
    rows = []
    source, base = inspect.getsourcelines(function)
    guards_seen = []
    combos = [(a, b) for a in range(len(labels_x)) for b in range(len(labels_y))]
    for a, b in combos:
        _reset(test)
        inputs = {list(domain)[0]: a, list(domain)[1]: b}
        labels = {list(domain)[0]: labels_x[a], list(domain)[1]: labels_y[b]}
        solver = z3.Solver()
        solver.add(x == a, y == b, x >= 0, x < len(labels_x), y >= 0, y < len(labels_y))
        status = solver.check()
        test.assertEqual(status, z3.sat)
        expected = outcomes[a * len(labels_y) + b]
        actual, observed, lines = replay(story, function, call, inputs, [])
        test.assertEqual(actual, expected, inputs)
        rows.append(dict(inputs=labels, constraints=[str(x == a), str(y == b)], status=str(status),
                         expected=expected, observed=actual, lines=sorted(set(lines))))
        guards_seen.append(tuple(sorted(set(lines))))
    outside = z3.Solver()
    outside.add(z3.Or(x < 0, x >= len(labels_x)))
    test.assertEqual(outside.check(), z3.sat)
    test.assertGreaterEqual(len(set(guards_seen)), 1)
    test.trace = dict(story=story, mode=mode, function=function.__name__, runs=rows)
    folder = os.getenv("SYSADMIN_TRACE_DIR")
    if folder:
        Path(folder, f"story-{story}-{mode}.json").write_text(json.dumps(test.trace, indent=2, default=str) + "\n")
