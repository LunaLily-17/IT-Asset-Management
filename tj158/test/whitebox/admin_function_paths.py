"""Helpers for the symbolic and concolic tests of the other System Admin functions.

Each function is tested with a short, numbered list of example inputs (0, 1, 2, ...).
For every example we know which if-checks in the real function are true or false.

* Symbolic execution: Z3 finds one input for each different path through the function.
  The test then runs the real function with that input and checks the result.
* Concolic testing: start with one real input and run the real function.
  Then flip one if-check at a time and let Z3 find an input that goes the other way,
  until every path has been run.
"""

import base64
import inspect
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import z3

from database import db_json
from services import auth_service as auth
from services import system_admin_service as admin
from tj158.test.accounts import OTHER_PASSWORD, PASSWORD

NOW = datetime(2026, 12, 22, 9, 0, tzinfo=timezone.utc)
FUTURE = (NOW + timedelta(minutes=10)).isoformat()
PAST = (NOW - timedelta(minutes=10)).isoformat()


# ------------------------------------------------------------------ watching lines
class observe:
    """Keep a list of the line numbers that run inside the real functions being tested."""

    def __init__(self, *functions):
        self.codes = {f.__code__ for f in functions}
        self.lines = []

    def __enter__(self):
        monitor = sys.monitoring
        self.tool = next(i for i in range(6) if monitor.get_tool(i) is None)
        monitor.use_tool_id(self.tool, "sysadmin admin-function paths")

        def on_line(code, line):
            if code in self.codes:
                self.lines.append(line)

        monitor.register_callback(self.tool, monitor.events.LINE, on_line)
        for code in self.codes:
            monitor.set_local_events(self.tool, code, monitor.events.LINE)
        return self

    def __exit__(self, *exc):
        monitor = sys.monitoring
        for code in self.codes:
            monitor.set_local_events(self.tool, code, 0)
        monitor.register_callback(self.tool, monitor.events.LINE, None)
        monitor.free_tool_id(self.tool)
        return False


def line_of(function, fragment, occurrence=0):
    """Find the line number of the text `fragment` inside `function` (use `occurrence` if it appears more than once)."""
    source, start = inspect.getsourcelines(function)
    hits = [start + i for i, text in enumerate(source) if fragment in text]
    return hits[occurrence]


def outcome(call):
    try:
        return call()
    except Exception as error:  # if it raises an error, use the error name as the result
        return type(error).__name__


def lock(case, username, attempts=0, until=FUTURE):
    user = case.user(username)
    user.failed_login_attempts = attempts
    user.locked_until = until
    case.repository.update(user)


def backup_folder(case):
    return Path(db_json.DB_FILE_PATH).parent / "backups"


# ------------------------------------------------------------------ the functions being tested
# For each function we store: its story, the real function(s), the example inputs,
# the if-checks, the expected result for each case, which case each input leads to,
# and a small runner that calls the real function with one input.

def _list_users(case, s):
    if s == 1:
        case.repository.replace_all([])
    return len(case.users.list_users())


def _get_user(case, s):
    target = [case.user_id("alex"), 99, "abc"][s]
    user = case.users.get_user(target)
    return None if user is None else user.username


def _get_by_username(case, s):
    user = case.users.get_by_username(["alex", "ALEX", "ghost", None][s])
    return None if user is None else user.username


def _set_password(case, s):
    target = 99 if s == 0 else case.user_id("alex")
    password = ["Secur3pass", "Secur3pass", "short1", "onlyletters"][s]
    if s != 0:
        lock(case, "alex", attempts=3)
    result = outcome(lambda: case.users.set_password(target, password, performed_by="1"))
    if isinstance(result, str):
        return result
    saved = case.user("alex")
    ok = (auth.verify_password(password, saved.password_hash) and saved.failed_login_attempts == 0
          and saved.locked_until is None and case.audit_events[-1][0] == "USER_PASSWORD_SET")
    return "reset" if ok else "unexpected"


def _unlock_user(case, s):
    lock(case, "alex", attempts=0)
    result = outcome(lambda: case.users.unlock_user(99 if s == 0 else case.user_id("alex"), performed_by="1"))
    if isinstance(result, str):
        return result
    saved = case.user("alex")
    ok = (saved.locked_until is None and saved.failed_login_attempts == 0
          and case.audit_events[-1][0] == "USER_UNLOCKED")
    return "unlocked" if ok else "unexpected"


def _list_locked_users(case, s):
    if s >= 1:
        lock(case, "alex", until=FUTURE)
    if s >= 2:
        lock(case, "win", until=PAST)
    if s >= 3:
        lock(case, "rohit", until=FUTURE)
    return sorted(u.username for u in case.users.list_locked_users(NOW.isoformat()))


def _hash_password(case, s):
    salt = None if s == 0 else b"0123456789abcdef"
    first = auth.hash_password(PASSWORD, salt)
    if s == 0:
        return "random salt" if first != auth.hash_password(PASSWORD, salt) else "unexpected"
    parts = first.split("$")
    same = first == auth.hash_password(PASSWORD, salt)
    uses_given_salt = parts[0] == "pbkdf2_sha256" and parts[2] == salt.hex()
    if same and uses_given_salt:
        return "fixed salt"
    return "unexpected"


def _verify_password(case, s):
    good = auth.hash_password(PASSWORD, b"0123456789abcdef")
    stored, password = [
        (None, PASSWORD),
        ("", PASSWORD),
        ("bcrypt$1$00$00", PASSWORD),
        ("not-a-hash", PASSWORD),
        ("pbkdf2_sha256$abc$zz$00", PASSWORD),
        (good, PASSWORD),
        (good, OTHER_PASSWORD),
    ][s]
    return auth.verify_password(password, stored)


def _create_access_token(case, s):
    token, ttl = auth.create_access_token(case.user("alex"), None if s == 0 else NOW)
    payload = auth.decode_access_token(token, None if s == 0 else NOW)
    if payload["sub"] != case.user_id("alex") or ttl <= 0:
        return "unexpected"
    if s == 1 and payload["iat"] != int(NOW.timestamp()):
        return "unexpected"
    return ["current time", "given time"][s]


def _decode_access_token(case, s):
    token, _ = auth.create_access_token(case.user("alex"), NOW)
    body, signature = token.split(".")

    def encode(payload):
        raw = base64.urlsafe_b64encode(json.dumps(payload).encode()).rstrip(b"=").decode()
        return f"{raw}.{auth._sign(raw)}"

    bad_body = base64.urlsafe_b64encode(b"not json").rstrip(b"=").decode()
    candidate = [
        "",
        "no-separator",
        f"{body}.{'A' * len(signature)}",
        f"{bad_body}.{auth._sign(bad_body)}",
        encode({"sub": 4}),
        token,
        token,
    ][s]
    now = NOW + timedelta(days=2) if s == 5 else NOW
    result = outcome(lambda: auth.decode_access_token(candidate, now))
    return result["sub"] if isinstance(result, dict) else result


def _resolve_user_from_token(case, s):
    token, _ = auth.create_access_token(case.user("alex"), datetime.now(timezone.utc))
    # A made-up user with ID 99, which does not exist in the demo data.
    class UnknownUser:
        user_id = 99
        role = "Employee"
        employee_id = None

    ghost, _ = auth.create_access_token(UnknownUser(), datetime.now(timezone.utc))
    if s == 3:
        case.users.deactivate_user(case.user_id("alex"))
    candidate = ["broken", ghost, token, token][s]
    result = auth.resolve_user_from_token(case.users, candidate)
    return None if result is None else result["username"]


def _is_locked(case, s):
    user = case.user("alex")
    user.locked_until = [None, PAST, NOW.isoformat(), FUTURE][s]
    return auth._is_locked(user, NOW)


def _seed_reference_data(case, s):
    if s == 0:
        db_json.DB["role_permissions"].clear()
        db_json.DB["asset_categories"].clear()
    admin.seed_reference_data()
    return [len(db_json.DB["role_permissions"]), len(db_json.DB["asset_categories"])]


def _get_all_roles(case, s):
    if s == 1:
        db_json.DB["role_permissions"].clear()
    return len(admin.get_all_roles())


def _get_role_permissions(case, s):
    result = outcome(lambda: admin.get_role_permissions(["Auditor", "Ghost"][s]))
    return result["role_id"] if isinstance(result, dict) else result


def _update_role_permissions(case, s):
    role = "Ghost" if s == 0 else "Auditor"
    permissions = [["audit:read"], ["audit:read"], ["root:all"], ["audit:read", "audit:export", "audit:read"]][s]
    result = outcome(lambda: admin.update_role_permissions(role, permissions, performed_by="1"))
    return result["permissions"] if isinstance(result, dict) else result


def _get_asset_categories(case, s):
    if s == 1:
        db_json.DB["asset_categories"].clear()
    return [c["category_id"] for c in admin.get_asset_categories()]


def _create_asset_category(case, s):
    if s == 2:
        db_json.DB["asset_categories"].clear()
    name, code = [("Tablet", "TAB"), ("Notebook", "lap"), ("Tablet", "TAB")][s]
    result = outcome(lambda: admin.create_asset_category(name, code, "Added by test", performed_by="1"))
    return [result["category_id"], result["code"]] if isinstance(result, dict) else result


def _update_asset_category(case, s):
    updates = [{}, {"name": "Laptops", "description": None}, {}][s]
    result = outcome(lambda: admin.update_asset_category(99 if s == 0 else 1, updates, performed_by="1"))
    if not isinstance(result, dict):
        return result
    return [result["name"], result["description"]]


def _get_asset_statuses(case, s):
    return admin.get_asset_statuses()


def _list_backups(case, s):
    folder = backup_folder(case)
    if s == 0:
        if folder.exists():
            for path in folder.glob("*"):
                path.unlink()
            folder.rmdir()
        return len(admin.list_backups())
    first = admin.create_backup(case.repository, "1")["backup_id"]
    if s >= 2:
        second = admin.create_backup(case.repository, "1")["backup_id"]
        (folder / f"{second}.json").write_text("{bad")
    if s == 3:
        (folder / f"{first}.json").write_text(json.dumps({"backup_id": first}))
    return len(admin.list_backups())


def _validate_backup(case, s):
    backup_id = admin.create_backup(case.repository, "1")["backup_id"]
    document = json.loads((backup_folder(case) / f"{backup_id}.json").read_text())
    if s == 0:
        document = ["not", "an", "object"]
    elif s == 1:
        document["users"] = "missing"
    elif s == 2:
        document["db"][next(iter(document["db"]))] = []
    elif s == 3:
        document["checksum"] = "0" * 64
    return outcome(lambda: admin.validate_backup(document)) or "valid"


def _read_backup(case, s):
    folder = backup_folder(case)
    good = admin.create_backup(case.repository, "1")["backup_id"]
    if s == 3:
        (folder / f"{good}.json").write_text("{bad")
    target = ["../etc/passwd", "BKP-20260101T000000Z-AAAAAA", good, good][s]
    result = outcome(lambda: admin._read_backup(target))
    return result["backup_id"] == good if isinstance(result, dict) else result


S = z3.Int("selector")

FUNCTIONS = {
    # user_service.py
    "list_users": dict(
        story=24,
        domain=["seeded store", "empty store"], guards=[], leaves={"seeded": 5, "empty": 0},
        order=["seeded", "empty"], run=_list_users),
    "get_user": dict(
        story=24, domain=["alex", "missing id", "non-numeric id"], guards=[],
        leaves={"found": "alex", "missing": None}, order=["found", "missing", "missing"], run=_get_user),
    "get_by_username": dict(
        story=24, domain=["alex", "ALEX", "ghost", "None"], guards=[],
        leaves={"found": "alex", "missing": None}, order=["found", "found", "missing", "missing"],
        run=_get_by_username),
    "set_password": dict(
        story=26, domain=["missing user", "valid password", "too short", "no digit"],
        guards=[("_require", "LookupError", S == 0), ("validate_password", "ValueError", z3.Or(S == 2, S == 3))],
        leaves={"missing": "LookupError", "weak": "ValueError", "reset": "reset"},
        order=["missing", "reset", "weak", "weak"], run=_set_password),
    "unlock_user": dict(
        story=26, domain=["missing user", "locked alex"],
        guards=[("_require", "LookupError", S == 0)],
        leaves={"missing": "LookupError", "unlocked": "unlocked"}, order=["missing", "unlocked"],
        run=_unlock_user),
    "list_locked_users": dict(
        story=26, domain=["nobody locked", "one current lock", "current + expired lock",
                                        "two current locks"],
        guards=[], leaves={"none": [], "one": ["alex"], "two": ["alex", "rohit"]},
        order=["none", "one", "one", "two"], run=_list_locked_users),
    # auth_service.py
    "hash_password": dict(
        story=25, domain=["no salt", "fixed salt"],
        guards=[("salt or secrets", "secrets.token_bytes", S == 0)],
        leaves={"random salt": "random salt", "fixed salt": "fixed salt"}, order=["random salt", "fixed salt"],
        run=_hash_password),
    "verify_password": dict(
        story=25,
        domain=["no hash", "empty hash", "other algorithm", "malformed hash", "bad hex", "right password",
                "wrong password"],
        guards=[("if not stored_hash", "return False", S <= 1),
                ("algorithm !=", "return False", S == 2, True),
                ("except (ValueError", "return False", z3.Or(S == 3, S == 4), True)],
        leaves={"no hash": False, "other algorithm": False, "malformed": False, "match": True,
                "mismatch": False},
        order=["no hash", "no hash", "other algorithm", "malformed", "malformed", "match", "mismatch"],
        run=_verify_password),
    "create_access_token": dict(
        story=25, domain=["now omitted", "now given"],
        guards=[("now = now or", "utc_now", S == 0)],
        leaves={"current time": "current time", "given time": "given time"},
        order=["current time", "given time"], run=_create_access_token),
    "decode_access_token": dict(
        story=25,
        domain=["empty", "no separator", "bad signature", "unreadable body", "missing exp",
                "expired", "valid"],
        guards=[("token.count", "Malformed token", S <= 1),
                ("compare_digest(signature", "Bad signature", S == 2),
                ("json.loads(_b64decode(body))", "Unreadable token", S == 3),
                ("not isinstance(payload, dict)", "Incomplete token", S == 4),
                ("int(payload[\"exp\"]) <= current_ts", "Token expired", S == 5)],
        leaves={"malformed": "InvalidToken", "bad signature": "InvalidToken", "unreadable": "InvalidToken",
                "incomplete": "InvalidToken", "expired": "InvalidToken", "valid": 4},
        order=["malformed", "malformed", "bad signature", "unreadable", "incomplete", "expired", "valid"],
        run=_decode_access_token),
    "resolve_user_from_token": dict(
        story=25, domain=["invalid token", "unknown user", "active user", "inactive user"],
        guards=[("decode_access_token(token)", "return None", S == 0),
                ("user is None or not user.active", "return None", z3.Or(S == 1, S == 3))],
        leaves={"invalid": None, "no active user": None, "resolved": "alex"},
        order=["invalid", "no active user", "resolved", "no active user"], run=_resolve_user_from_token),
    "is_account_locked": dict(
        story=26, domain=["never locked", "lock expired", "lock ends now", "lock active"],
        guards=[], leaves={"not locked": False, "locked": True}, order=["not locked", "not locked",
                                                                      "not locked", "locked"],
        run=_is_locked),
    # system_admin_service.py
    "seed_reference_data": dict(
        story=23, domain=["empty database", "already seeded"],
        guards=[("if changed", "db_json.save_db", S == 0)],
        leaves={"seeded": [4, 4], "unchanged": [4, 4]}, order=["seeded", "unchanged"],
        run=_seed_reference_data),
    "get_all_roles": dict(
        story=23, domain=["seeded roles", "no roles"], guards=[],
        leaves={"roles": 4, "none": 0}, order=["roles", "none"], run=_get_all_roles),
    "get_role_permissions": dict(
        story=23, domain=["Auditor", "unknown role"],
        guards=[("permissions is None", "NotFound", S == 1)],
        leaves={"found": "Auditor", "missing": "NotFound"}, order=["found", "missing"],
        run=_get_role_permissions),
    "update_role_permissions": dict(
        story=23, domain=["unknown role", "valid list", "unknown permission", "duplicates"],
        guards=[("role_id not in", "NotFound", S == 0), ("if invalid", "ValueError", S == 2)],
        leaves={"missing": "NotFound", "unknown permission": "ValueError", "updated": ["audit:read"],
                "deduplicated": ["audit:export", "audit:read"]},
        order=["missing", "updated", "unknown permission", "deduplicated"], run=_update_role_permissions),
    "get_asset_categories": dict(
        story=23, domain=["seeded categories", "no categories"], guards=[],
        leaves={"categories": [1, 2, 3, 4], "none": []}, order=["categories", "none"],
        run=_get_asset_categories),
    "create_asset_category": dict(
        story=23, domain=["new code", "duplicate code (lower case)", "empty list"],
        guards=[("if any(", "already exists", S == 1)],
        leaves={"created": [5, "TAB"], "duplicate": "Conflict", "first": [1, "TAB"]},
        order=["created", "duplicate", "first"], run=_create_asset_category),
    "update_asset_category": dict(
        story=23, domain=["missing category", "rename, keep description", "no changes"],
        guards=[("category is None", "NotFound", S == 0)],
        leaves={"missing": "NotFound", "renamed": ["Laptops", "Portable computing devices"],
                "unchanged": ["Laptop", "Portable computing devices"]},
        order=["missing", "renamed", "unchanged"], run=_update_asset_category),
    "get_asset_statuses": dict(
        story=23, domain=["fixed status list"], guards=[],
        leaves={"statuses": [{"value": v} for v in admin.ASSET_STATUSES]}, order=["statuses"],
        run=_get_asset_statuses),
    "list_backups": dict(
        story=27,
        domain=["no backups folder", "one good backup", "good + damaged JSON", "good replaced by incomplete"],
        guards=[("not folder.exists", "return []", S == 0),
                ("_summary(_read_backup", "continue", S >= 2)],
        leaves={"no folder": 0, "listed": 1, "damaged skipped": 1, "incomplete skipped": 0},
        order=["no folder", "listed", "damaged skipped", "incomplete skipped"], run=_list_backups),
    "validate_backup": dict(
        story=28,
        domain=["not an object", "users not a list", "collection not an object", "checksum mismatch", "valid"],
        guards=[("not isinstance(document, dict)", "BackupInvalid", S == 0),
                ("not isinstance(users, list)", "BackupInvalid", S == 1),
                ("not isinstance(items, dict)", "BackupInvalid", S == 2),
                ("document.get(\"checksum\") !=", "BackupInvalid", S == 3)],
        leaves={"root": "BackupInvalid", "sections": "BackupInvalid", "collection": "BackupInvalid",
                "checksum": "BackupInvalid", "valid": "valid"},
        order=["root", "sections", "collection", "checksum", "valid"], run=_validate_backup),
    "read_backup": dict(
        story=28, domain=["malformed id", "unknown id", "valid id", "damaged file"],
        guards=[("BACKUP_ID_PATTERN", "NotFound", S == 0), ("not path.exists", "NotFound", S == 1),
                ("json.load(handle)", "BackupInvalid", S == 3)],
        leaves={"malformed": "NotFound", "unknown": "NotFound", "loaded": True, "damaged": "BackupInvalid"},
        order=["malformed", "unknown", "loaded", "damaged"], run=_read_backup),
}


def _watched(name):
    from services.user_service import UserService

    table = {
        "list_users": [UserService.list_users], "get_user": [UserService.get_user],
        "get_by_username": [UserService.get_by_username], "set_password": [UserService.set_password],
        "unlock_user": [UserService.unlock_user], "list_locked_users": [UserService.list_locked_users],
        "hash_password": [auth.hash_password], "verify_password": [auth.verify_password],
        "create_access_token": [auth.create_access_token], "decode_access_token": [auth.decode_access_token],
        "resolve_user_from_token": [auth.resolve_user_from_token], "is_account_locked": [auth._is_locked],
        "seed_reference_data": [admin.seed_reference_data], "get_all_roles": [admin.get_all_roles],
        "get_role_permissions": [admin.get_role_permissions],
        "update_role_permissions": [admin.update_role_permissions],
        "get_asset_categories": [admin.get_asset_categories],
        "create_asset_category": [admin.create_asset_category],
        "update_asset_category": [admin.update_asset_category],
        "get_asset_statuses": [admin.get_asset_statuses], "list_backups": [admin.list_backups],
        "validate_backup": [admin.validate_backup], "read_backup": [admin._read_backup],
    }
    return table[name]


def _reset(case):
    from tj158.test.whitebox.paths import _reset as reset

    reset(case)
    admin.seed_reference_data()
    case.audit_events.clear()


# Some lines (like `return False` or `continue`) are used by more than one if-check,
# so the line alone cannot show which check ran. The result check covers those cases.
SHARED = {"return False", "return None", "continue", "return []"}

RAISES = {"LookupError", "ValueError", "NotFound", "Conflict", "BackupInvalid", "InvalidToken",
          "Malformed token", "Bad signature", "Unreadable token", "Incomplete token", "Token expired"}


def _entails(point, predicate):
    solver = z3.Solver()
    solver.add(point, z3.Not(predicate))
    return solver.check() == z3.unsat


def _path_conditions(spec):
    """For each example input, list which if-checks are true or false.

    If the function has if-checks, the list follows them in order until one is true.
    If the function has no if-checks (lookups and lists), there is only one path,
    so each input is simply its own case.
    """
    guards = spec["guards"]
    paths = []
    for index in range(len(spec["domain"])):
        if not guards:
            paths.append([S == index])
            continue
        point = S == index
        prefix = []
        for guard in guards:
            predicate = guard[2]
            # This if-check is true for this input when Z3 shows it can never be false.
            taken = _entails(point, predicate)
            prefix.append(predicate if taken else z3.Not(predicate))
            if taken:
                break
        paths.append(prefix)
    return paths


def _run(case, name, spec, selector):
    _reset(case)
    with observe(*_watched(name)) as seen:
        result = spec["run"](case, selector)
    return result, sorted(set(seen.lines))


def _check_lines(case, name, spec, selector, lines):
    """Check that the lines that ran in the real function match the if-checks we expected for this input."""
    watched = _watched(name)[0]
    conditions = _path_conditions(spec)[selector]
    for guard, condition in zip(spec["guards"], conditions):
        decision, branch = guard[0], guard[1]
        taken = not z3.is_not(condition)
        # An if-check inside `try` may never run if an earlier line raises an error (the 4th item marks these).
        if len(guard) == 3 or taken:
            case.assertIn(line_of(watched, decision), lines, (name, selector, decision))
        # A `raise` has no separate line of its own, and `a or b` keeps its branch on the if line.
        if branch not in RAISES and line_of(watched, branch) != line_of(watched, decision) \
                and branch not in SHARED:
            case.assertEqual(line_of(watched, branch) in lines, taken, (name, selector, branch, lines))
        if taken:
            break
    return [str(c) for c in conditions]


def symbolic(case, name):
    """Ask Z3 for one input for each different path, run the real function with it, and check the result."""
    spec = FUNCTIONS[name]
    size = len(spec["domain"])
    bounds = [S >= 0, S < size]
    paths = _path_conditions(spec)
    leaves = {}
    for selector, leaf in enumerate(spec["order"]):
        leaves.setdefault(leaf, selector)
    rows = []
    for leaf, selector in leaves.items():
        conditions = paths[selector]
        solver = z3.Solver()
        # Some cases follow the same lines through the code (lookups with different data).
        # Keep them apart by only allowing the inputs that belong to this case.
        members = [S == i for i, other in enumerate(spec["order"]) if other == leaf]
        solver.add(*bounds, *conditions, z3.Or(*members))
        status = solver.check()
        case.assertEqual(status, z3.sat, (name, leaf))
        model = solver.model().eval(S, model_completion=True).as_long()
        case.assertEqual(spec["order"][model], leaf, (name, leaf, model))
        observed, lines = _run(case, name, spec, model)
        case.assertEqual(observed, spec["leaves"][leaf], (name, leaf, model))
        pc = _check_lines(case, name, spec, model, lines)
        rows.append(dict(leaf=leaf, path_condition=pc, result=str(status), selector=model,
                         input=spec["domain"][model], expected=spec["leaves"][leaf], observed=observed,
                         lines=lines))
    outside = z3.Solver()
    outside.add(*bounds, z3.Or(S < 0, S >= size))
    case.assertEqual(outside.check(), z3.unsat)
    rows.append(dict(leaf="infeasible outside domain", path_condition=[str(z3.Or(S < 0, S >= size))],
                     result="unsat"))
    case.assertEqual(len(rows) - 1, len(set(spec["order"])))
    case.trace = dict(function=name, story=spec["story"], mode="symbolic_execution", runs=rows)
    _evidence(case.trace)


def concolic(case, name, seed=0):
    """Start with one real input and run the real function.
    Then flip one if-check at a time and let Z3 find an input that goes the other way,
    until every path has been run."""
    spec = FUNCTIONS[name]
    size = len(spec["domain"])
    bounds = [S >= 0, S < size]
    paths = _path_conditions(spec)
    pending = [("seed", seed)]
    visited, seen_paths, rows = set(), {}, []
    while pending:
        origin, selector = pending.pop(0)
        if selector in visited:
            continue
        visited.add(selector)
        leaf = spec["order"][selector]
        observed, lines = _run(case, name, spec, selector)
        case.assertEqual(observed, spec["leaves"][leaf], (name, leaf, selector))
        pc = _check_lines(case, name, spec, selector, lines)
        conditions = paths[selector]
        seen_paths.setdefault(tuple(pc), observed)
        flips = []
        for i in range(len(conditions)):
            flipped = conditions[:i] + [z3.Not(conditions[i])]
            solver = z3.Solver()
            solver.add(*bounds, *flipped)
            status = solver.check()
            flip = dict(negated=str(z3.Not(conditions[i])), prefix=[str(c) for c in flipped],
                        result=str(status))
            flip["inputs"] = []
            while status == z3.sat:  # one flipped check can match more than one input
                new = solver.model().eval(S, model_completion=True).as_long()
                flip["inputs"].append(new)
                pending.append((f"{selector} flip {i}", new))
                solver.add(S != new)
                status = solver.check()
            flips.append(flip)
        rows.append(dict(**{"from": origin}, selector=selector, input=spec["domain"][selector],
                         path_condition=pc, observed=observed, lines=lines, flips=flips))
    distinct = set()
    for path in paths:
        distinct.add(tuple(str(condition) for condition in path))
    case.assertEqual(set(seen_paths), distinct, (name, seen_paths))
    case.trace = dict(function=name, story=spec["story"], mode="concolic_testing", runs=rows)
    _evidence(case.trace)


def _evidence(trace):
    import os

    folder = os.getenv("SYSADMIN_TRACE_DIR")
    if folder:
        Path(folder, f"admin-{trace['function']}-{trace['mode']}.json").write_text(
            json.dumps(trace, indent=2, default=str) + "\n")
