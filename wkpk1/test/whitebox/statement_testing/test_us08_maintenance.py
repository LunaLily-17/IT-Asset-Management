from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from terminal.asset_manager import AssetManagerMenu
from terminal.ui import Logout
from wkpk1.test.maintenance import Maintenance, START, db_json, life


class Terminal(Maintenance):
    def test_repair_workflow(self):
        # Completion sets the default date and releases the asset without losing notes.
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        answers = ["10", "1", self.key.lower(), "", "2", "Replace fan", START, "", "Shop", "10",
                   "2", self.key, "1", "In Progress", "", "Opened",
                   "2", self.key, "1", "Completed", "", "Fixed", "3", self.key, "0", "0"]
        output = StringIO()
        with patch("builtins.input", side_effect=answers), redirect_stdout(output), self.assertRaises(Logout):
            menu.run()
        db_json.load_db()
        record, = life.get_maintenance_history(self.key)
        self.assertIn(record["maintenance_id"], output.getvalue())
        self.assertEqual(record["status"], "Completed")
        self.assertEqual(record["completion_date"], record["updated_at"][:10])
        self.assertEqual([n["note"] for n in record["notes"]], ["Opened", "Fixed"])
        self.assertEqual(self.status(), "Available")
