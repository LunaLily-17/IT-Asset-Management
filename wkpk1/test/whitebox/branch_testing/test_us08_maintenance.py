from contextlib import redirect_stdout
from datetime import datetime, timezone
from io import StringIO
from unittest.mock import patch

from terminal.asset_manager import AssetManagerMenu
from terminal.ui import ExitApp, Logout, table
from wkpk1.test.maintenance import Maintenance, db_json, life, service


class Guards(Maintenance):
    def test_allocation_and_retirement(self):
        record = self.add()
        self.reject(life.WorkflowConflict, self.record)
        self.change(record, "In Progress")
        self.reject(service.AssetAssignmentConflict, service.assign_asset, self.key, self.assignment, "42")
        self.reject(life.WorkflowConflict, self.record)
        self.change(record, "Completed")
        self.record()
        self.assertEqual(self.status(), "Retired")

    def test_default_completion(self):
        record = self.add()
        with patch.object(life, "_now", return_value=datetime(2025, 1, 2, tzinfo=timezone.utc)):
            self.assertEqual(self.change(record, "Completed")["completion_date"], "2025-01-02")
            self.reject(ValueError, self.change, self.add(start_date="2025-01-03"), "Completed")

    def test_rollback_on_save_failure(self):
        row = self.add("In Progress")
        with patch("database.db_json.os.replace", side_effect=OSError("save failed")):
            self.reject(OSError, self.change, row, "Completed", notes="Failed")
            self.reject(OSError, self.add, "In Progress", key=self.other)
        db_json.load_db()
        self.assertEqual(self.status(), "Under Maintenance")
        self.assertEqual(life.get_maintenance_history(self.key), [row])
        self.assertEqual(life.get_maintenance_history(self.other), [])

    def test_menu_recovery(self):
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        self.add()
        answers = ["99", "10", "2", self.other, "2", self.key, "bad", "0", "2",
                   "1", "b", "1", "", "invalid", "1", "1", "Repair", "Fix", "bad", "",
                   "", "", "bad", "-1", "nan", "0", "0"]
        output = StringIO()
        with patch("builtins.input", side_effect=answers), redirect_stdout(output), self.assertRaises(Logout):
            menu.run()
        self.assertIn("Choose a number from 1 to 1", output.getvalue())
        self.assertIn("cost:", output.getvalue())
        self.assertEqual(len(life.get_maintenance_history(self.key)), 1)

    def test_interrupted_input(self):
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        with patch("terminal.ui._interactive", return_value=True), redirect_stdout(StringIO()):
            with patch("builtins.input", side_effect=["10", "1", self.key, EOFError()]), self.assertRaises(ExitApp):
                menu.run()
        self.assertEqual(life.get_maintenance_history(self.key), [])

    def test_id_collision(self):
        from uuid import UUID

        first = self.add()
        suffix = first["maintenance_id"].split("-")[1]
        with patch.object(life, "uuid4", side_effect=[UUID(suffix + "0" * 20), UUID(int=1)]):
            second = self.add(description="Inspection")
        self.assertNotEqual(first["maintenance_id"], second["maintenance_id"])
        self.assertEqual(life.get_maintenance_history(self.key), [first, second])

    def test_empty_and_invalid_database(self):
        db_json.DB_FILE_PATH.unlink()
        db_json.load_db()
        with redirect_stdout(StringIO()), self.assertRaises(LookupError):
            AssetManagerMenu({"user_id": "42"}, None).add_maintenance()
        for malformed in ("[]", '{"maintenance_records": []}'):
            db_json.DB_FILE_PATH.write_text(malformed)
            with self.assertRaises(ValueError):
                db_json.load_db()

    def test_filtered_availability(self):
        for key, category in ((self.key, "Hardware"), (self.other, "Software")):
            row = self.add("In Progress", key=key)
            active, = service.list_assets(category)
            self.assertEqual((active["asset_id"], active["status"]), (key, "Under Maintenance"))
            self.change(row, "Completed")
            released, = service.list_assets(category)
            self.assertEqual(released["status"], "Available")

    def test_menu_recovers_after_save_failure(self):
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        answers = ["10", "1", self.key, "In Progress", "unknown", "Repair", "Fan", "", "", "", "", "x"]
        output = StringIO()
        with patch.object(db_json, "save_db", side_effect=OSError("disk full")):
            with patch("builtins.input", side_effect=answers), redirect_stdout(output), self.assertRaises(ExitApp):
                menu.run()
        self.assertIn("disk full", output.getvalue())
        self.assertIn("Choose a number from 1 to 4", output.getvalue())
        self.assertEqual(self.status(), "Available")
        self.assertEqual(life.get_maintenance_history(self.key), [])

    def test_failed_final_audit_keeps_asset_unavailable(self):
        first = self.add("In Progress")
        last = self.add("In Progress")
        self.change(first, "Completed")
        self.reject(ValueError, self.change, last, "Completed", completion_date="2024-02-28")
        # An audit failure must undo both cancellation and release.
        with patch.object(life.audit_service, "new_audit_entry", side_effect=RuntimeError("audit unavailable")):
            self.reject(RuntimeError, self.change, last, "Cancelled", notes="Not committed")
        db_json.load_db()
        self.assertEqual(self.status(), "Under Maintenance")
        self.assertIn(last, life.get_maintenance_history(self.key))
        self.reject(service.AssetAssignmentConflict, service.assign_asset, self.key, self.assignment, "42")
        self.reject(life.WorkflowConflict, self.record)
        self.change(last, "Cancelled", notes="Closed")
        self.assertEqual(self.status(), "Available")
        events = [e for e in db_json.DB["audit_logs"].values() if e.get("maintenance_id") == last["maintenance_id"]]
        self.assertEqual([(e["status"], e["performed_by"]) for e in events],
                         [("In Progress", "42"), ("Cancelled", "43")])

    def test_shared_table_boolean_and_list_cells(self):
        output = StringIO()
        rows = [{"open": True, "notes": ["Fan checked", "Part ordered"]},
                {"open": False, "notes": ["Repair complete"]}]
        with redirect_stdout(output):
            table(rows, [("open", "Open"), ("notes", "Notes")])
        lines = [" ".join(line.split()) for line in output.getvalue().splitlines()]
        self.assertIn("yes Fan checked, Part ordered", lines)
        self.assertIn("no Repair complete", lines)


    def test_status_id_retries_after_collision(self):
        from uuid import UUID
        db_json.DB["asset_status_history"]["HIS-000000000000"] = {"asset_id":"other"}
        with patch.object(life,"uuid4",side_effect=[UUID(int=1),UUID(int=2),UUID(int=1<<80)]):
            self.add("In Progress")
        rows = db_json.load_db()["asset_status_history"]
        self.assertEqual(len(rows),2)
        self.assertEqual(rows["HIS-000000000000"]["asset_id"],"other")
        self.assertEqual(rows["HIS-000000000001"]["new_status"],"Under Maintenance")
