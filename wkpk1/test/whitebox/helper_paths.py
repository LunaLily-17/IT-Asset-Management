"""US-01 finite symbolic contracts for helper boundaries and their real callees."""

from collections import deque
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
import sys
from unittest.mock import patch
from uuid import UUID

from fastapi import HTTPException
import z3

from routes.asset import create_asset
from services import audit_service
from terminal.asset_manager import AssetManagerMenu
from terminal.ui import Logout
from wkpk1.test.registration import (
    HW,
    SW,
    db_json,
    service,
    HardwareRegistrationRequest,
    SoftwareRegistrationRequest,
)
from wkpk1.test.registration_flows import answers


# Each operation returns observed decisions in evaluation order. Early exits
# truncate the predicates. No branch is inferred solely from an input flag.
def storage(case, present, root, collection):
    path = db_json.DB_FILE_PATH.with_name("probe.json")
    if path.exists():
        path.unlink()
    if present:
        path.write_text(
            ("{}" if collection else '{"hardware_assets":[]}') if root else "[]"
        )
    with patch.object(db_json, "DB_FILE_PATH", path), patch.object(
        db_json, "save_db", wraps=db_json.save_db
    ) as save:
        try:
            result = db_json.load_db()
        except ValueError as exc:
            case.assertTrue(present)
            case.assertFalse(root and collection)
            case.assertFalse(save.called)
            case.assertIn("hardware_assets" if root else "root", str(exc))
            return (
                [True, True, False] if "hardware_assets" in str(exc) else [True, False]
            ), str(exc)
        case.assertTrue(not present or (root and collection))
        case.assertEqual(result, {name: {} for name in db_json.COLLECTIONS})
        case.assertTrue(path.is_file())
        return ([False] if save.called else [True, True, True]), (
            "initialized" if save.called else "loaded"
        )


def normalise(case, present):
    actual = service._normalise("  Straße " if present else None)
    case.assertEqual(actual, "strasse" if present else None)
    return [actual is not None], actual


def actor(case, known, detail):
    entry = audit_service.new_audit_entry(
        "ASSET_REGISTERED", 42 if known else None, asset_id="HW-1" if detail else None
    )
    case.assertEqual(entry["performed_by"], "42" if known else None)
    case.assertTrue(entry["timestamp"].endswith("+00:00"))
    case.assertEqual(entry.get("asset_id"), "HW-1" if detail else None)
    return [entry["performed_by"] is not None, "asset_id" in entry], entry[
        "performed_by"
    ]


def menu(case, authenticated, software, cancel, virtual):
    session = {"full_name": "Tester"}
    if authenticated:
        session["user_id"] = 42
    try:
        view = AssetManagerMenu(session, None)
    except KeyError as exc:
        case.assertEqual(exc.args, ("user_id",))
        return [False], "missing user_id"
    case.assertEqual(view.actor_id, 42)
    data = SW if software else dict(HW)
    if virtual and not software:
        data.update(asset_type="Virtual Machine", manufacturer="", model="")
    stream = StringIO()
    prompts = answers(data)
    if cancel:
        prompts = prompts[:2] + ["b"]
    with patch("builtins.input", side_effect=prompts + ["0"]), redirect_stdout(
        stream
    ), case.assertRaises(Logout):
        view.run()
    text = stream.getvalue()
    if "Cancelled." in text:
        case.assertFalse(any(db_json.DB.values()))
        return [True, "Software type:" in text, True], "cancelled"
    case.assertIn("Registered ", text)
    (event,) = db_json.DB["audit_logs"].values()
    case.assertEqual(event["performed_by"], "42")
    record = service.get_asset(event["asset_id"])
    case.assertEqual(record["asset_type"], data["asset_type"])
    branch = [True, record["category"] == "Software", False]
    if record["category"] == "Hardware":
        branch.append(record["manufacturer"] is None)
    return branch, record["asset_type"]


def route(case, supported, software, purchased, warranty, duplicate):
    if not supported:
        with case.assertRaises(TypeError):
            service.register_asset(None)
        case.assertFalse(any(db_json.DB.values()))
        return [False], "unsupported"
    data = dict(SW if software else HW)
    if purchased:
        data["purchase_date"] = "2025-10-10"
    if not software and warranty:
        data["warranty_expiry"] = "2027-01-01"
    cls = SoftwareRegistrationRequest if software else HardwareRegistrationRequest
    req = cls(**data)
    first = create_asset(req)
    for key in ("purchase_date", "warranty_expiry"):
        case.assertEqual(first.get(key), data.get(key))
    path = [True, first["category"] == "Software", first["purchase_date"] is not None]
    if "warranty_expiry" in first:
        path.append(first["warranty_expiry"] is not None)
    field = "installation_id" if software else "serial_number"
    second = cls(
        **dict(data, **{field: data[field].lower() if duplicate else "another"})
    )
    before = db_json.DB_FILE_PATH.read_bytes()
    try:
        result = create_asset(second)
    except HTTPException as exc:
        case.assertEqual(exc.status_code, 409)
        case.assertEqual(db_json.DB_FILE_PATH.read_bytes(), before)
        case.assertEqual(len(db_json.DB["audit_logs"]), 1)
        return path + [True], "409"
    case.assertNotEqual(first["asset_id"], result["asset_id"])
    case.assertEqual(len(db_json.load_db()["audit_logs"]), 2)
    return path + [False], "created"


def persist(case, retry, fail):
    key = "HW-" + "A" * 12
    collection = db_json.DB["hardware_assets"]
    collection[key] = {"serial_number": "other"}
    db_json.save_db()
    before = db_json.DB_FILE_PATH.read_bytes()
    ids = [UUID(hex=c * 32) for c in ("ab" if retry else "b")]
    with patch.object(service, "uuid4", side_effect=ids) as draw, patch.object(
        db_json.os, "replace", wraps=db_json.os.replace
    ) as swap:
        if fail:
            swap.side_effect = OSError("disk full")
        try:
            result = service.register_hardware(HardwareRegistrationRequest(**HW), 42)
        except OSError as exc:
            case.assertEqual(str(exc), "disk full")
            case.assertEqual(before, db_json.DB_FILE_PATH.read_bytes())
            case.assertFalse(db_json.DB["audit_logs"])
            case.assertEqual(list(db_json.DB["hardware_assets"]), [key])
            return [draw.call_count == 2, True], "rollback"
        case.assertEqual(result["asset_id"], "HW-" + "B" * 12)
        case.assertEqual(len(db_json.load_db()["audit_logs"]), 1)
        return [draw.call_count == 2, False], "saved"


# Boolean input order and guard depths in the chosen environment.
MODELS = [
    (normalise, "present", lambda b: 1),
    (actor, "known detail", lambda b: 2),
    (
        storage,
        "present root collection",
        lambda b: 1 if not b[0] else 2 if not b[1] else 3,
    ),
    (
        menu,
        "authenticated software cancel virtual",
        lambda b: 1 if not b[0] else 3 if b[1] or b[2] else 4,
    ),
    (
        route,
        "supported software purchased warranty duplicate",
        lambda b: 1 if not b[0] else 5,
    ),
    (persist, "retry fail", lambda b: 2),
]


def explore(case, concolic):
    case.trace = []
    for fn, names, depth in MODELS:
        variables = z3.Bools(names)

        def guard(bits):
            indices = list(range(depth(bits)))
            if fn is route and bits[0] and bits[1]:
                indices.remove(3)
            return tuple(indices)

        def solve(expressions):
            solver = z3.Solver()
            solver.add(*expressions)
            case.assertEqual(solver.check(), z3.sat)
            model = solver.model()
            return [z3.is_true(model.eval(v, model_completion=True)) for v in variables]

        def literals(indices, values):
            return [
                variables[i] if b else z3.Not(variables[i])
                for i, b in zip(indices, values)
            ]

        paths = {}
        for bits in product([False, True], repeat=len(variables)):
            indices = guard(bits)
            paths[tuple(bits[i] for i in indices)] = indices
        pending = deque()
        if concolic:
            pending.append(([False] * len(variables), "seed"))
        else:
            for values, indices in paths.items():
                pending.append((solve(literals(indices, values)), "symbolic"))
        seen = set()
        while pending:
            bits, origin = pending.popleft()
            db_json.DB.clear()
            db_json.DB.update(db_json._empty_db())
            db_json.save_db()
            calls = []

            def profile(frame, event, arg):
                if (
                    event == "call"
                    and frame.f_globals.get("__name__")
                    in {
                        "services.asset_service",
                        "services.audit_service",
                        "terminal.asset_manager",
                        "models.asset_request",
                        "models.asset_schema",
                        "routes.asset",
                        "database.db_json",
                    }
                    and not frame.f_code.co_name.startswith("<")
                ):
                    calls.append(
                        frame.f_globals["__name__"] + "." + frame.f_code.co_qualname
                    )

            previous = sys.getprofile()
            sys.setprofile(profile)
            try:
                taken, result = fn(case, *bits)
            finally:
                sys.setprofile(previous)
            signature = tuple(taken)
            indices = guard(bits)
            case.assertEqual(signature, tuple(bits[i] for i in indices))
            if signature in seen:
                continue
            seen.add(signature)
            conditions = literals(paths[signature], taken)
            expected = {
                "normalise": "strasse" if bits[0] else None,
                "actor": "42" if bits[0] else None,
                "storage": (
                    "initialized"
                    if not bits[0]
                    else "loaded" if all(bits) else "invalid root or collection"
                ),
                "menu": (
                    (
                        "missing user_id"
                        if not bits[0]
                        else (
                            "cancelled"
                            if bits[2]
                            else (
                                "Application"
                                if bits[1]
                                else "Virtual Machine" if bits[3] else "Laptop"
                            )
                        )
                    )
                    if fn is menu
                    else None
                ),
                "route": (
                    "unsupported" if not bits[0] else "409" if bits[-1] else "created"
                ),
                "persist": "rollback" if bits[-1] else "saved",
            }[fn.__name__]
            if expected != "invalid root or collection":
                case.assertEqual(result, expected)
            record = dict(
                expected=expected,
                model=fn.__name__,
                iteration=len(seen),
                origin=origin,
                inputs=dict(zip(names.split(), bits)),
                condition=list(map(str, conditions)),
                observed=result,
                calls=list(dict.fromkeys(calls)),
                flips=[],
            )
            if not concolic:
                record["result"] = "sat"
            case.trace.append(record)
            if concolic:
                for i in reversed(range(len(conditions))):
                    prefix = conditions[:i] + [z3.Not(conditions[i])]
                    solution = solve(prefix)
                    record["flips"].append(
                        dict(
                            negated=str(conditions[i]),
                            constraints=list(map(str, prefix)),
                            result="sat",
                            solution=solution,
                        )
                    )
                    pending.append((solution, f"{len(seen)} flip {i}"))
        case.assertEqual(seen, set(paths))
