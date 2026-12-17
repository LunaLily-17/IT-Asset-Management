"""Bounded environment for symbolic replay and concrete path observation."""

from contextlib import ExitStack
from unittest.mock import patch
from uuid import UUID

import z3

from terminal.asset_manager import AssetManagerMenu
from terminal.ui import Logout
from wkpk1.test.registration import db_json, service

FLAGS = z3.Bools("software duplicate collision disk_failure")


def replay(case, values):
    """One existing record, at most one ID collision, one registration, optional failed swap."""
    software, duplicate, collision, disk_failure = values
    db_json.DB.clear()
    db_json.DB.update(db_json._empty_db())
    prefix, identifier = (
        ("SW", "installation_id") if software else ("HW", "serial_number")
    )
    collection = "software_assets" if software else "hardware_assets"
    existing = prefix + "-" + "A" * 12
    db_json.DB[collection][existing] = {identifier: "taken"}
    db_json.save_db()
    original = db_json.DB_FILE_PATH.read_bytes()
    key = "TAKEN" if duplicate else "fresh"
    answers = (
        ["2", "Application", "Editor", "HQ", "", "", "", "Vendor", "Editor", "1", key]
        if software
        else ["1", "Laptop", "Laptop", "HQ", "", "", "", "Dell", "X", key, "", ""]
    )
    menu = AssetManagerMenu({"user_id": 42, "full_name": "Test"}, None)
    draws = [UUID(hex=c * 32) for c in ("ab" if collision else "b")]
    with ExitStack() as stack:
        stack.enter_context(patch("builtins.input", side_effect=answers + ["0"]))
        output = stack.enter_context(patch("builtins.print"))
        hw = stack.enter_context(
            patch.object(service, "register_hardware", wraps=service.register_hardware)
        )
        sw = stack.enter_context(
            patch.object(service, "register_software", wraps=service.register_software)
        )
        draw = stack.enter_context(patch.object(service, "uuid4", side_effect=draws))
        swap = stack.enter_context(
            patch.object(db_json.os, "replace", wraps=db_json.os.replace)
        )
        if disk_failure:
            swap.side_effect = OSError("disk full")
        with case.assertRaises(Logout):
            menu.run()
    messages = " ".join(str(c.args[0]) for c in output.call_args_list if c.args)
    case.assertEqual(hw.call_count + sw.call_count, 1)
    case.assertEqual(sw.called, software)
    case.assertEqual(swap.called, not duplicate)
    observed = ["software" if sw.called else "hardware"]
    predicates = [FLAGS[0] if sw.called else z3.Not(FLAGS[0])]
    if "already registered" in messages:
        case.assertFalse(draw.called)
        predicates.append(FLAGS[1])
        observed.append("duplicate")
    else:
        case.assertIn(draw.call_count, (1, 2))
        predicates.extend(
            [z3.Not(FLAGS[1]), FLAGS[2] if draw.call_count == 2 else z3.Not(FLAGS[2])]
        )
        observed.append(f"{draw.call_count} draws")
        failed = "disk full" in messages
        predicates.append(FLAGS[3] if failed else z3.Not(FLAGS[3]))
        observed.append("rollback" if failed else "registered")
    expected = (
        "duplicate" if duplicate else "rollback" if disk_failure else "registered"
    )
    case.assertEqual(observed[-1], expected)
    case.assertEqual(draw.call_count, 0 if duplicate else 1 + int(collision))
    success = expected == "registered"
    case.assertEqual(len(db_json.DB[collection]), 1 + int(success))
    case.assertEqual(len(db_json.DB["audit_logs"]), int(success))
    if success:
        case.assertIn("Registered " + prefix + "-" + "B" * 12, messages)
    else:
        case.assertEqual(original, db_json.DB_FILE_PATH.read_bytes())
    case.assertEqual(len(db_json.load_db()[collection]), 1 + int(success))
    return predicates, observed, expected


def solve(constraints):
    solver = z3.Solver()
    solver.add(*constraints)
    status = solver.check()
    if status != z3.sat:
        return str(status), None
    model = solver.model()
    return str(status), [
        z3.is_true(model.eval(flag, model_completion=True)) for flag in FLAGS
    ]
