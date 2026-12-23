from unittest.mock import patch
from wkpk1.test.registration import (
    Registration,
    HW,
    SW,
    VM,
    OK,
    INVALID,
    DUP,
    rows,
    service,
    db_json,
)
from models.asset_request import HardwareRegistrationRequest


class Branches(Registration):
    def test_br_001_invalid_dispatch(self):
        """US01-BR-001 #2 branch register_asset • unsupported object in empty DB raises TypeError."""
        with self.assertRaises(TypeError):
            service.register_asset(object())
        self.assertFalse(any(db_json.DB.values()))

    def test_br_002_atomic_failure(self):
        """US01-BR-002 #2 branch _save_registration • failed swap raises OSError without asset or event."""
        request = HardwareRegistrationRequest(**HW)
        with patch.object(
            db_json.os, "replace", side_effect=OSError("disk full")
        ), self.assertRaises(OSError):
            service.register_asset(request)
        self.assertFalse(any(db_json.DB.values()))
        self.assertFalse(any(db_json.load_db().values()))
        self.assertFalse(db_json.DB_FILE_PATH.with_suffix(".json.tmp").exists())

    def test_br_003_null_normalisation(self):
        """US01-BR-003 #2 branch _normalise • absent value remains absent."""
        self.assertIsNone(service._normalise(None))


rows(
    Branches,
    "PATH",
    [
        (
            "physical_dates",
            dict(HW, purchase_date="2026-01-01", warranty_expiry="2027-01-01"),
            OK,
            None,
        ),
        ("virtual_no_model", VM, OK, None),
        ("software", SW, OK, None),
        ("hardware_conflict", HW, DUP, HW),
        ("software_conflict", SW, DUP, SW),
        ("no_id", dict(HW, serial_number=None), INVALID, None),
        ("no_model", dict(HW, model=None), INVALID, None),
    ],
)


class Edges(Registration):
    def test_br_004_load_alternatives(self):
        """US01-BR-004 #2 branch load_db • missing file initializes storage, malformed root and collection raise ValueError without replacing inventory."""
        from pathlib import Path

        with patch.object(
            db_json, "DB_FILE_PATH", db_json.DB_FILE_PATH.with_name("fresh.json")
        ):
            self.assertEqual(db_json.load_db(), db_json._empty_db())
            for raw in ("[]", '{"hardware_assets":[]}'):
                Path(db_json.DB_FILE_PATH).write_text(raw)
                with self.assertRaises(ValueError):
                    db_json.load_db()
                self.assertEqual(db_json.DB, db_json._empty_db())

    def test_br_005_retry_and_conflict(self):
        """US01-BR-005 #2 branch create_asset • unrelated hardware, ID collision retry, duplicate HTTP conflict."""
        from routes.asset import create_asset
        from fastapi import HTTPException
        from uuid import UUID

        request = HardwareRegistrationRequest(**HW)
        first = create_asset(request)
        candidate = UUID(hex=first["asset_id"][3:] + "0" * 20)
        with patch.object(
            service, "uuid4", side_effect=[candidate, UUID(int=1)]
        ) as draw:
            second = create_asset(HardwareRegistrationRequest(**VM))
        self.assertEqual(draw.call_count, 2)
        self.assertNotEqual(first["asset_id"], second["asset_id"])
        before = db_json.DB_FILE_PATH.read_bytes()
        with self.assertRaises(HTTPException) as conflict:
            create_asset(request)
        self.assertEqual(conflict.exception.status_code, 409)
        self.assertEqual(before, db_json.DB_FILE_PATH.read_bytes())

    def test_br_006_virtual_and_software(self):
        """US01-BR-006 #2 branch run • VM omits manufacturer and model, software follows, logout exits menu."""
        from terminal.asset_manager import AssetManagerMenu
        from terminal.ui import Logout

        menu = AssetManagerMenu({"user_id": 42, "full_name": "Test"}, None)
        answers = [
            "1",
            "Virtual Machine",
            "VM",
            "HQ",
            "",
            "",
            "",
            "",
            "",
            "",
            "vm1",
            "",
            "2",
            "Application",
            "App",
            "HQ",
            "",
            "",
            "",
            "V",
            "P",
            "1",
            "app",
            "0",
        ]
        with patch("builtins.input", side_effect=answers), patch(
            "builtins.print"
        ), self.assertRaises(Logout):
            menu.run()
        db = db_json.load_db()
        (vm,) = db["hardware_assets"].values()
        self.assertIsNone(vm["manufacturer"])
        self.assertEqual(vm["unique_identifier"], "vm1")
        self.assertEqual(len(db["software_assets"]), 1)

    def test_br_014_correct_invalid_purchase_inputs(self):
        """US01-BR-014 #2 Invalid choices, dates and costs retry before one registration."""
        from datetime import date
        from terminal.asset_manager import AssetManagerMenu
        from terminal.ui import Logout

        menu = AssetManagerMenu({"user_id": 42, "full_name": "Test"}, None)
        keys = [
            "invalid", "1", "unknown", "1", "", "Laptop", "HQ",
            "2025-02-29", "today", "", "abc", "-1", "0",
            "Dell", "Latitude", "SN-1", "", "", "0",
        ]
        with patch("builtins.input", side_effect=keys), patch("builtins.print"), self.assertRaises(Logout):
            menu.run()
        db = db_json.load_db()
        asset, = db["hardware_assets"].values()
        self.assertEqual(asset["asset_type"], "Laptop")
        self.assertEqual(asset["purchase_date"], date.today().isoformat())
        self.assertEqual(asset["cost"], 0)
        self.assertEqual(len(db["audit_logs"]), 1)


class MenuRecovery(Registration):
    def test_unknown_prefix(self):
        """US01-BR-007 #2 branch get_asset • unknown prefixes cannot resolve a record."""
        self.assertIsNone(service.get_asset("UNKNOWN-1"))

    def test_interactive_eof(self):
        """US01-BR-008 #2 branch run_menu • EOF during hardware registration must not save."""
        from contextlib import redirect_stdout
        from io import StringIO
        from terminal.asset_manager import AssetManagerMenu
        from terminal.ui import ExitApp
        stream = StringIO("bad\n1\n")
        stream.isatty = lambda: True
        output = StringIO()
        with patch("sys.stdin",stream),redirect_stdout(output),self.assertRaises(ExitApp):
            AssetManagerMenu({"user_id":"42","full_name":"Manager"},None).run()
        self.assertIn("Please enter a number",output.getvalue())
        self.assertFalse(any(db_json.load_db().values()))

    def test_date_default_and_exit(self):
        """US01-BR-009 #2 branch ask_date • valid explicit default, then exit."""
        from terminal.ui import ask_date, run_menu, ExitApp
        with patch("builtins.input",side_effect=["","x"]):
            self.assertEqual(str(ask_date("Purchase",default="2024-02-29")),"2024-02-29")
            with self.assertRaises(ExitApp):
                run_menu("Registration",[])
