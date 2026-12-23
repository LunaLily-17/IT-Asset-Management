from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from terminal.asset_manager import AssetManagerMenu
from terminal.ui import ExitApp, Logout
from wkpk1.test.asset_update import Update, db_json, life, service
from wkpk1.test.retirement import DISPOSAL, request


class Failures(Update):
    def test_missing_and_disposed(self):
        self.reject("HW-missing", {"location": "Lab"}, life.AssetNotFound)
        life.retire_or_dispose(self.hw, request("Dispose", **DISPOSAL), "2")
        self.reject(self.hw, {"location": "Lab"}, life.WorkflowConflict)

    def test_atomic_save_failure(self):
        with patch("database.db_json.os.replace", side_effect=OSError("save failed")):
            self.reject(self.sw, {"version": "4"}, OSError)
        self.assertEqual(db_json.load_db()["software_assets"][self.sw]["version"], "1")

    def test_empty_terminal_edit(self):
        menu = AssetManagerMenu({"user_id": "42"}, None)
        answers = ["invalid", self.hw] + [""] * 8
        with patch("builtins.input", side_effect=answers), redirect_stdout(StringIO()):
            with self.assertRaisesRegex(ValueError, "at least one"):
                menu.update_asset()
        self.assertEqual(self.events(), [])

    def test_menu_validation_and_cancel(self):
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        output = StringIO()
        answers = ["99", "9", "", "1", "b", "9", self.sw, "", "", "", "today", "bad", "-1", "nan", "", "0"]
        with patch("builtins.input", side_effect=answers), redirect_stdout(output):
            with self.assertRaises(Logout):
                menu.run()
        self.assertIn("Cancelled", output.getvalue())
        self.assertIn("cost:", output.getvalue())
        self.assertEqual(self.events(), [])

    def test_empty_inventory(self):
        db_json.DB_FILE_PATH.unlink()
        db_json.load_db()
        with redirect_stdout(StringIO()), self.assertRaises(LookupError):
            AssetManagerMenu({"user_id": "42"}, None).update_asset()

    def test_reload_invalid_inventory(self):
        for data in ("[]", '{"hardware_assets": []}'):
            db_json.DB_FILE_PATH.write_text(data)
            with self.assertRaises(ValueError):
                db_json.load_db()
            self.assertIn(self.hw, db_json.DB["hardware_assets"])

    def test_updated_inventory_by_category(self):
        for key, category in ((self.hw, "Hardware"), (self.sw, "Software")):
            edited = life.update_asset(key, {"title": "New title"}, "42")
            listing = service.list_assets(category)
            self.assertIn(edited, listing)
            self.assertEqual({row["category"] for row in listing}, {category})

    def test_disposed_menu_error(self):
        life.retire_or_dispose(self.hw, request("Dispose", **DISPOSAL), "2")
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        output = StringIO()
        answers = ["9", self.hw, "Replacement"] + [""] * 7 + ["0"]
        with patch("builtins.input", side_effect=answers), redirect_stdout(output):
            with self.assertRaises(Logout):
                menu.run()
        self.assertIn("Disposed assets cannot be edited", output.getvalue())
        self.assertEqual(self.events(), [])

    def test_invalid_id_and_mixed_edits(self):
        self.assertIsNone(service.get_asset("unknown"))
        self.reject("unknown", {"title": "Edited"}, life.AssetNotFound)
        self.reject(self.hw, {"location": "Lab", "version": "2"})
        self.reject(self.sw, {"version": "2", "manufacturer": "Dell"})
        self.reject(self.hw, {"title": None, "cost": 10})
        self.reject(self.hw, {"manufacturer": "HP", "model": None})

    def test_interrupted_interactive_edit(self):
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        answers = ["9", self.hw, "Unsaved title", EOFError()]
        before = db_json.DB_FILE_PATH.read_bytes()
        with patch("terminal.ui._interactive", return_value=True), redirect_stdout(StringIO()):
            with patch("builtins.input", side_effect=answers), self.assertRaises(ExitApp):
                menu.run()
        self.assertEqual(service.get_asset(self.hw)["title"], "Laptop")
        self.assertEqual(self.events(), [])
        self.assertEqual(db_json.DB_FILE_PATH.read_bytes(), before)

    def test_audit_failure_preserves_previous_edit(self):
        # Roll back to the first saved edit, not the original inventory.
        saved = life.update_asset(self.sw, {"version": "2"}, "42")
        disk = db_json.DB_FILE_PATH.read_bytes()
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        answers = ["9", self.sw, "Changed", "", "", "", "", "3", "x"]
        output = StringIO()
        with patch.object(life.audit_service, "new_audit_entry", side_effect=RuntimeError("audit failure")):
            with patch("builtins.input", side_effect=answers), redirect_stdout(output), self.assertRaises(ExitApp):
                menu.run()
        self.assertIn("audit failure", output.getvalue())
        self.assertNotIn("Saved ", output.getvalue())
        self.assertEqual(service.get_asset(self.sw), saved)
        self.assertEqual(db_json.DB_FILE_PATH.read_bytes(), disk)
        db_json.load_db()
        event, = self.events()
        self.assertEqual(event["changes"], {"version": {"old": "1", "new": "2"}})


    def test_exit_after_cancelled_selection(self):
        from terminal.ui import ask_date, table
        output = StringIO()
        with redirect_stdout(output), patch("builtins.input",side_effect=["9","b","x"]), self.assertRaises(ExitApp):
            AssetManagerMenu({"user_id":"42","full_name":"Manager"},None).run()
        self.assertIn("Cancelled",output.getvalue())
        with patch("builtins.input",return_value=""):
            self.assertEqual(ask_date("Purchase date",default="2024-02-29").isoformat(),"2024-02-29")
        with redirect_stdout(output):
            table([{"fields":["model","title"],"saved":False,"note":"X"*35}],
                  [("fields","Fields"),("saved","Saved"),("note","Note")])
        self.assertIn("model, title",output.getvalue())
        self.assertIn("no",output.getvalue())
        self.assertIn("X"*29+"…",output.getvalue())
        self.assertFalse(self.events())
