"""Shared disposable inventory and persistence checks for US-04 and US-05."""

from contextlib import contextmanager
from copy import deepcopy
from datetime import date
from pathlib import Path
import re

import pytest

from database import db_json as db
from models.asset_request import AssetAssignmentRequest
from models.asset_lifecycle_schema import AssetTransferRequest
from services import asset_service as assets, asset_lifecycle_service as life
from wkpk1.test.registration import HW, SW, HardwareRegistrationRequest, SoftwareRegistrationRequest

START = date(2024, 2, 29)
ACTOR = "42"


@pytest.fixture
def inventory(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_FILE_PATH", tmp_path / "inventory.json")
    monkeypatch.setattr(db, "DB", db._empty_db())
    db.DB["employees"].update(
        E1={"status": "Active"}, E2={"status": "Active"}, E3={"status": "Inactive"}
    )
    hardware = assets.register_asset(HardwareRegistrationRequest(**HW), ACTOR)
    software = assets.register_asset(SoftwareRegistrationRequest(**SW), ACTOR)
    return {"Hardware": hardware["asset_id"], "Software": software["asset_id"], "Missing": "absent"}


def assign(key, employee="E1", due=None, start=START, actor=ACTOR, **fields):
    request = AssetAssignmentRequest(
        employee_id=employee, assignment_date=start, due_date=due, **fields
    )
    return assets.assign_asset(key, request, actor)


def transfer(key, employee="E2", when=START, due=None, actor=ACTOR):
    request = AssetTransferRequest(to_employee_id=employee, transfer_date=when, due_date=due)
    return life.transfer_asset(key, request, actor)


@contextmanager
def unchanged(error):
    before = deepcopy(db.DB)
    disk = db.DB_FILE_PATH.read_bytes()
    with pytest.raises(error):
        yield
    assert db.DB == before
    assert db.DB_FILE_PATH.read_bytes() == disk


def check_holder(key, employee, event):
    saved = db.load_db()
    asset = assets.find_assignment_asset(key)
    assert asset["assigned_employee_id"] == employee
    active = [
        row
        for row in saved["asset_assignments"].values()
        if row["asset_id"] == key and row["status"] == "Active"
    ]
    assert [row["employee_id"] for row in active] == ([employee] if employee else [])
    if employee:
        assert asset["status"] == "Assigned"
        assert assets.get_current_asset_assignment(key) == active[0]
    entry = list(saved["audit_logs"].values())[-1]
    assert (entry["asset_id"], entry["event_type"], entry["performed_by"]) == (key, event, ACTOR)
    return entry


def frames(issue, name):
    """Use the generator's numbered choices, including singleton error frames."""
    path = Path(__file__).resolve().parents[2] / "docs/testing" / f"issue-{issue}" / f"{name}.tsl"
    result = []
    for block in re.split(r"Test Case\s+", path.read_text())[1:]:
        number = int(block.split()[0])
        choices = dict(re.findall(r"^ +([A-Za-z]+) +: +(.+)$", block, re.M))
        result.append(pytest.param(choices, id=f"{name}_frame_{number}"))
    return result


def menu_session(answers, *, interactive=False, eof=False):
    """Drive the real menu through stdin, ending with logout or a closed pipe."""
    from contextlib import redirect_stdout
    from io import StringIO
    from unittest.mock import patch
    from terminal.asset_manager import AssetManagerMenu
    from terminal.ui import ExitApp, Logout

    stream = StringIO("\n".join(["6", *answers, *([] if eof else ["0", "0"])]) + "\n")
    stream.isatty = lambda: interactive
    output = StringIO()
    manager = AssetManagerMenu({"user_id": ACTOR, "full_name": "Manager"}, None)
    with patch("sys.stdin", stream), redirect_stdout(output), pytest.raises(
        ExitApp if eof else Logout
    ):
        manager.run()
    assert stream.read() == ""
    return output.getvalue()
