from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from terminal.asset_manager import AssetManagerMenu
from terminal.ui import Logout
from wkpk1.test.asset_update import Update, db_json, service


class Terminal(Update):
    def test_menu_edits(self):
        # A blank keeps the old value. An explicit zero must replace the cost.
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        hardware = ["9", self.hw, "", "Lab", "", "bad", "2024-02-29", "0", "", "Pro", "2028-01-01"]
        software = ["9", self.sw.lower(), "", "", "", "", "", "3"]
        output = StringIO()
        with patch("builtins.input", side_effect=hardware + software + ["0"]), redirect_stdout(output):
            with self.assertRaises(Logout):
                menu.run()
        db_json.load_db()
        record = service.get_asset(self.hw)
        self.assertEqual((record["title"], record["location"], record["cost"]), ("Laptop", "Lab", 0))
        self.assertEqual((record["purchase_date"], record["warranty_expiry"]), ("2024-02-29", "2028-01-01"))
        self.assertEqual(record["model"], "Pro")
        self.assertEqual(service.get_asset(self.sw)["version"], "3")
        self.assertEqual([e["performed_by"] for e in self.events()], ["42", "42"])
