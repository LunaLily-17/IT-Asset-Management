from contextlib import redirect_stdout
from datetime import datetime, timezone
from io import StringIO
from unittest.mock import patch

from terminal.asset_manager import AssetManagerMenu
from terminal.ui import Logout
from wkpk1.test.licence import Licences, TODAY, db_json, life


class Terminal(Licences):
    def test_menu_and_secret(self):
        # Check the displayed assessment for key exposure after registration.
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        key = "example-123456789"
        output = StringIO()
        self.install()
        answers = ["11", "1", "1", "Vendor", "Editor", "1", key, str(TODAY), "PO1",
                   "2", "3", "1", "0", "0"]
        now = datetime.combine(TODAY, datetime.min.time(), timezone.utc)
        with patch.object(life, "_now", return_value=now), redirect_stdout(output):
            with patch("builtins.input", side_effect=answers), self.assertRaises(Logout):
                menu.run()
            result, = db_json.DB["licence_assessments"].values()
            with patch("builtins.input", side_effect=["11", "4", result["assessment_id"], "0", "0"]):
                with self.assertRaises(Logout):
                    menu.run()
        text = output.getvalue()
        self.assertNotIn(key, text)
        self.assertIn("****-6789", text)
        self.assertIn(result["assessment_id"], text)
        self.assertIn("Compliant", text)
        self.assertIn("Assessed by", text)
        self.assertEqual(result["assessed_by"], "42")
        self.assertEqual(result["installations"], 1)
