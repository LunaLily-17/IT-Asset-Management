from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch
from terminal.asset_manager import AssetManagerMenu
from terminal.ui import Logout
from wkpk1.test.registration import Registration, db_json


class Statements(Registration):
    def test_st_001_menu_round_trip(self):
        """US01-ST-001 #2 statement AssetManagerMenu.run • empty inventory, register laptop and editor then logout, expect two stored records."""
        menu = AssetManagerMenu({"user_id": 42, "full_name": "Tester"}, None)
        answers = [
            "1",
            "Laptop",
            "Laptop",
            "HQ",
            "2025-02-01",
            "Shop",
            "30",
            "Dell",
            "X",
            "S",
            "",
            "2027-01-01",
            "2",
            "Application",
            "Editor",
            "HQ",
            "",
            "",
            "",
            "Vendor",
            "Editor",
            "1",
            "I",
            "0",
        ]
        stream = StringIO()
        with redirect_stdout(stream), patch(
            "builtins.input", side_effect=answers
        ), self.assertRaises(Logout):
            menu.run()
        db = db_json.load_db()
        self.assertEqual(stream.getvalue().count("Registered "), 2)
        (laptop,) = db["hardware_assets"].values()
        (editor,) = db["software_assets"].values()
        self.assertEqual(laptop["warranty_expiry"], "2027-01-01")
        self.assertEqual(laptop["cost"], 30)
        self.assertEqual(editor["installation_id"], "I")
        self.assertEqual(
            {e["asset_id"] for e in db["audit_logs"].values()},
            {laptop["asset_id"], editor["asset_id"]},
        )

    def test_st_002_rejection_statements(self):
        """US01-ST-002 #2 statement register_asset • invalid requests, unsupported dispatch, duplicates and IO rollback leave original disk intact."""
        from wkpk1.test.registration import HW, SW, service
        from models.asset_request import (
            HardwareRegistrationRequest,
            SoftwareRegistrationRequest,
        )
        from routes.asset import create_asset
        from fastapi import HTTPException
        from pydantic import ValidationError

        with self.assertRaises(TypeError):
            service.register_asset(None)
        for missing in ("serial_number", "manufacturer"):
            with self.assertRaises(ValidationError):
                HardwareRegistrationRequest(**dict(HW, **{missing: None}))
        for request in (
            HardwareRegistrationRequest(**HW),
            SoftwareRegistrationRequest(**SW),
        ):
            before = db_json.DB_FILE_PATH.read_bytes()
            with patch.object(
                db_json, "save_db", side_effect=OSError
            ), self.assertRaises(OSError):
                create_asset(request)
            self.assertEqual(db_json.DB_FILE_PATH.read_bytes(), before)
            record = create_asset(request)
            with self.assertRaises(HTTPException) as error:
                create_asset(request)
            self.assertEqual(error.exception.status_code, 409)
            self.assertEqual(service.get_asset(record["asset_id"]), record)
        self.assertEqual(len(db_json.DB["audit_logs"]), 2)

    def test_st_003_storage_errors(self):
        """US01-ST-003 #2 statement load_db • initialize and reject non-object root or collections on startup."""
        with patch.object(
            db_json, "DB_FILE_PATH", db_json.DB_FILE_PATH.with_name("new.json")
        ):
            self.assertFalse(any(db_json.load_db().values()))
            for invalid in ("false", '{"audit_logs":42}'):
                db_json.DB_FILE_PATH.write_text(invalid)
                with self.assertRaises(ValueError):
                    db_json.load_db()
                self.assertFalse(any(db_json.DB.values()))
