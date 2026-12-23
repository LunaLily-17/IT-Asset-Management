from copy import deepcopy
from unittest.mock import patch

from database import db_json
from wkpk1.test.retirement import Retirement


class Rollback(Retirement):
    def test_save_failure(self):
        before = deepcopy(db_json.DB)
        with patch.object(db_json.os, "replace", side_effect=OSError), self.assertRaises(OSError):
            self.record()
        self.assertEqual(db_json.DB, before)
        self.assertEqual(db_json.load_db(), before)

    def test_menu_retries_and_cancellation(self):
        # Cancelling after several retries must leave no partial retirement.
        from contextlib import redirect_stdout
        from io import StringIO

        from terminal.asset_manager import AssetManagerMenu
        from terminal.ui import Logout

        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        keys = ["99", "7", "b", "7", "9", "unknown", "1", "9", "bad", "1", "bad", "",
                "", "Old", "", "", "", "maybe", "", "7", "1", "1", "", "x" * 501, "", "", "", "y",
                "7", "1", "1", "", "Old", "", "", "", "b", "8", "1", "0"]
        output = StringIO()
        with patch("builtins.input", side_effect=keys), redirect_stdout(output), self.assertRaises(Logout):
            menu.run()
        self.assertIn("reason", output.getvalue())
        self.assertIn("Cancelled", output.getvalue())
        self.assertEqual(db_json.DB["asset_retirements"], {})

    def test_history_without_inventory(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from pathlib import Path

        from terminal.asset_manager import AssetManagerMenu
        from terminal.ui import ExitApp

        with patch.object(db_json, "DB_FILE_PATH", Path(db_json.DB_FILE_PATH).with_name("empty.json")):
            db_json.load_db()
            output = StringIO()
            with patch("builtins.input", side_effect=["8", "x"]), redirect_stdout(output), self.assertRaises(ExitApp):
                AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None).run()
            self.assertIn("no assets", output.getvalue())


from uuid import UUID
from wkpk1.test.retirement import life, service, DISPOSAL


class RetirementStorage(Retirement):
    def test_status_history_collision_retries(self):
        db_json.DB["asset_status_history"]["HIS-000000000000"] = {"asset_id":"other"}
        # Only the third UUID changes the 12-digit prefix used for the ID.
        with patch.object(life, "uuid4", side_effect=[UUID(int=1), UUID(int=2), UUID(int=1<<80)]):
            self.record()
        history = db_json.load_db()["asset_status_history"]
        self.assertEqual(len(history),2)
        self.assertEqual(history["HIS-000000000000"]["asset_id"], "other")

    def test_retirement_identifier_preserves_prior_record(self):
        first = self.record()
        collision = UUID(hex=first["retirement_id"][4:] + "0"*20)
        with patch.object(life, "uuid4", side_effect=[collision, UUID(int=1), UUID(int=2)]):
            second = self.record(action="Dispose", **DISPOSAL)
        rows = db_json.load_db()["asset_retirements"]
        self.assertEqual((len(rows),rows[first["retirement_id"]]),(2,first))
        self.assertNotEqual(first["retirement_id"],second["retirement_id"])

    def test_malformed_store_and_missing_lookup(self):
        with self.assertRaises(life.AssetNotFound):
            life.get_disposal_records("absent")
        for data in ("[]", '{"asset_retirements": []}'):
            db_json.DB_FILE_PATH.write_text(data)
            with self.assertRaises(ValueError):
                db_json.load_db()
            self.assertEqual(db_json.DB_FILE_PATH.read_text(), data)

    def test_exit_before_approval(self):
        from terminal.asset_manager import AssetManagerMenu
        from terminal.ui import ExitApp
        with patch("builtins.input", side_effect=["7","1","2",EOFError]), self.assertRaises(ExitApp):
            AssetManagerMenu({"user_id":"42","full_name":"Manager"},None).run()
        self.assertFalse(db_json.load_db()["asset_retirements"])
