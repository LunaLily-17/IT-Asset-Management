from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from unittest.mock import patch
from uuid import UUID

from models.asset_lifecycle_schema import AssetTransferRequest
from terminal.asset_manager import AssetManagerMenu
from terminal.ui import ExitApp, Logout, ask, ask_choice, table
from wkpk1.test.lifecycle import AVAILABLE, HELD, Lifecycle, life
from wkpk1.test.maintenance import db_json, service


class Rejections(Lifecycle):
    def test_unknown_source(self):
        db_json.DB["hardware_assets"][self.key]["status"] = "Unknown"
        db_json.save_db()
        self.reject(life.WorkflowConflict, self.move, AVAILABLE)
        self.reject(life.WorkflowConflict, self.move, HELD)

    def test_save_and_audit_rollback(self):
        self.move(HELD)
        with patch.object(db_json.os, "replace", side_effect=OSError("disk full")):
            self.reject(OSError, self.move, AVAILABLE)
        with patch.object(life.audit_service, "new_audit_entry", side_effect=RuntimeError("audit unavailable")):
            self.reject(RuntimeError, self.move, AVAILABLE)
        db_json.load_db()
        self.assertEqual(self.status(), HELD)
        self.assertEqual(len(self.history()), 1)

    def test_history_id_collision(self):
        ids = [UUID(int=n << 96) for n in (1, 1, 2)]
        with patch.object(life, "uuid4", side_effect=ids):
            self.move(HELD)
            self.move(AVAILABLE)
        first, second = self.history()
        self.assertNotEqual(first["history_id"], second["history_id"])

    def test_inventory_status_by_category(self):
        for key, category in [(self.key, "Hardware"), (self.other, "Software")]:
            self.move(HELD, key=key)
            row, = service.list_assets(category)
            self.assertEqual((row["asset_id"], row["status"]), (key, HELD))

    def test_menu_cancel_and_rejections(self):
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        before = deepcopy(db_json.DB)
        answers = ["99", "12", "1", "", "invalid", self.key, "bad", HELD, "back",
                   "1", self.key, AVAILABLE, "Retry", "1", self.key, "2", "x" * 501, "0", "0"]
        output = StringIO()
        with patch("builtins.input", side_effect=answers), redirect_stdout(output), self.assertRaises(Logout):
            menu.run()
        self.assertIn("Cancelled", output.getvalue())
        self.assertIn("not permitted", output.getvalue())
        self.assertIn("reason:", output.getvalue())
        self.assertEqual(db_json.DB, before)

    def test_interrupted_session(self):
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        answers = ["12", "1", self.key, HELD, EOFError()]
        with patch("terminal.ui._interactive", return_value=True), redirect_stdout(StringIO()):
            with patch("builtins.input", side_effect=answers), self.assertRaises(ExitApp):
                menu.run()
        self.assertEqual(self.history(), [])

    def test_missing_and_invalid_history_storage(self):
        db_json.DB_FILE_PATH.unlink()
        db_json.load_db()
        with redirect_stdout(StringIO()), self.assertRaises(LookupError):
            AssetManagerMenu({"user_id": "42"}, None).status_history()
        for data in ("[]", '{"asset_status_history": []}'):
            db_json.DB_FILE_PATH.write_text(data)
            with self.assertRaises(ValueError):
                db_json.load_db()

    def test_menu_save_failure_and_exit(self):
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        before = deepcopy(db_json.DB)
        answers = ["12", "1", self.key, HELD, "Inspect", "x"]
        output = StringIO()
        with patch.object(db_json, "save_db", side_effect=OSError("disk full")):
            with patch("builtins.input", side_effect=answers), redirect_stdout(output), self.assertRaises(ExitApp):
                menu.run()
        self.assertIn("disk full", output.getvalue())
        self.assertNotIn("is now Under Maintenance", output.getvalue())
        self.assertEqual(db_json.DB, before)
        self.assertEqual(self.history(), [])

    def test_legacy_history_display(self):
        self.move(HELD)
        row, = db_json.DB["asset_status_history"].values()
        row.update(reason=None, changed_by=None)
        db_json.save_db()
        db_json.load_db()
        output = StringIO()
        with patch("builtins.input", return_value=self.key), redirect_stdout(output):
            AssetManagerMenu({"user_id": "42"}, None).status_history()
        self.assertIn("Available Under Maintenance - - lifecycle", " ".join(output.getvalue().split()))

    def test_transfer_return_and_manual_release(self):
        db_json.DB["employees"]["E2"] = {"status": "Active"}
        service.assign_asset(self.key, self.assignment, "42")
        life.transfer_asset(self.key, AssetTransferRequest(to_employee_id="E2"), "42")
        self.reject(life.WorkflowConflict, self.move, HELD)
        life.record_return(self.key, None, "Damaged", None, "43")
        self.add("Completed", completion_date="2024-03-01")
        self.reject(ValueError, self.move, AVAILABLE, "  ")
        with patch.object(db_json.os, "replace", side_effect=OSError("disk full")):
            self.reject(OSError, self.move, AVAILABLE)
        self.move(AVAILABLE, "Repair verified")
        db_json.load_db()
        # Separate the hold caused by the return from the later manual release.
        rows = self.history()
        self.assertEqual([(r["source"], r["new_status"]) for r in rows],
                         [("return", HELD), ("lifecycle", AVAILABLE)])
        self.assertLessEqual(rows[0]["changed_at"], rows[1]["changed_at"])
        event, = [e for e in db_json.DB["audit_logs"].values() if e["event_type"] == "ASSET_STATUS_CHANGED"]
        self.assertEqual((event["asset_id"], event["performed_by"], event["reason"]),
                         (self.key, "42", "Repair verified"))

    def test_shared_prompt_defaults(self):
        with patch("builtins.input", side_effect=["", ""]), redirect_stdout(StringIO()):
            self.assertEqual(ask_choice("Status", [AVAILABLE, HELD], default=HELD), HELD)
            self.assertIsNone(ask("Optional notes", required=False))

    def test_shared_table_formats_transition_summary(self):
        rows = [{"allowed": life.is_transition_allowed(source, target), "states": [source, target]}
                for source, target in [(AVAILABLE, HELD), ("Assigned", AVAILABLE)]]
        output = StringIO()
        with redirect_stdout(output):
            table(rows, [("allowed", "Allowed"), ("states", "From, to")])
        lines = [" ".join(line.split()) for line in output.getvalue().splitlines()]
        self.assertIn("yes Available, Under Maintenance", lines)
        self.assertIn("no Assigned, Available", lines)
