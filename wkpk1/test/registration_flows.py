"""Reusable US-01 adapters for real terminal sessions and route calls."""

from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch
from fastapi import HTTPException
from routes.asset import create_asset
from terminal.asset_manager import AssetManagerMenu
from terminal.ui import Logout
from wkpk1.test.registration import (
    Registration,
    db_json,
    HardwareRegistrationRequest,
    SoftwareRegistrationRequest,
)


def answers(data):
    hw = data["category"] == "Hardware"
    fields = ["asset_type", "title", "location", "purchase_date", "supplier", "cost"]
    fields += (
        [
            "manufacturer",
            "model",
            "serial_number",
            "unique_identifier",
            "warranty_expiry",
        ]
        if hw
        else ["vendor", "product", "version", "installation_id"]
    )
    return ["1" if hw else "2"] + [str(data.get(k, "")) for k in fields]


class Flow(Registration):
    def start(self):
        path = db_json.DB_FILE_PATH.with_name("first-run.json")
        self.enterContext(patch.object(db_json, "DB_FILE_PATH", path))
        self.assertFalse(path.exists())
        self.assertFalse(any(db_json.load_db().values()))
        self.assertTrue(path.is_file())
        self.trace = []

    def terminal(self, *commands):
        stream = StringIO()
        menu = AssetManagerMenu({"user_id": 42, "full_name": "Tester"}, None)
        with patch(
            "builtins.input", side_effect=[*commands, "0"]
        ) as responses, redirect_stdout(stream), self.assertRaises(Logout):
            menu.run()
        self.assertEqual(responses.call_count, len(commands) + 1)
        self.menu_visits = sum(
            c.args[0].startswith("Choose an option") for c in responses.call_args_list
        )
        text = stream.getvalue()
        self.assertNotIn("Something went wrong", text)
        self.trace.append(
            dict(
                menu_visits=self.menu_visits,
                answers=commands,
                output=[
                    line.strip()
                    for line in text.splitlines()
                    if line.strip().startswith(("Registered ", "Error:", "Cancelled."))
                ],
            )
        )
        return text

    def route(self, data, conflict=False):
        cls = (
            HardwareRegistrationRequest
            if data["category"] == "Hardware"
            else SoftwareRegistrationRequest
        )
        try:
            request = cls(**data)
        except ValueError as error:
            self.fail(f"Valid route input rejected: {error}")
        before = db_json.DB_FILE_PATH.read_bytes()
        if conflict:
            with self.assertRaises(HTTPException) as caught:
                create_asset(request)
            self.assertEqual(caught.exception.status_code, 409)
            self.assertEqual(before, db_json.DB_FILE_PATH.read_bytes())
            self.trace.append(dict(request=data, status=caught.exception.status_code))
        else:
            record = create_asset(request)
            self.assertEqual(record["status"], "Available")
            self.trace.append(dict(request=data, returned=record["asset_id"]))
            return record

    def inventory(self, expected):
        db = db_json.load_db()
        records = [*db["hardware_assets"].values(), *db["software_assets"].values()]
        self.assertEqual(len(records), len(expected))
        self.assertEqual(len({r["asset_id"] for r in records}), len(records))
        self.assertFalse(db["asset_assignments"])
        events = list(db["audit_logs"].values())
        self.assertCountEqual(
            [e["asset_id"] for e in events], [r["asset_id"] for r in records]
        )
        for item in expected:
            self.assertTrue(
                any(all(r[k] == v for k, v in item.items()) for r in records), item
            )
        self.assertTrue(
            all(
                r["status"] == "Available" and r["assigned_employee_id"] is None
                for r in records
            )
        )
        self.trace.append(dict(saved=len(records), events=len(events)))
        return records
