from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from terminal.asset_manager import AssetManagerMenu
from terminal.ui import Logout
from wkpk1.test.lifecycle import HELD, Lifecycle


class Terminal(Lifecycle):
    def test_status_and_history(self):
        # Read history again to distinguish the saved reason from the prompt text.
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        answers = ["12", "2", self.key, "1", self.key.lower(), "2", "Safety check", "2", "1", "0", "0"]
        output = StringIO()
        with patch("builtins.input", side_effect=answers), redirect_stdout(output), self.assertRaises(Logout):
            menu.run()
        self.assertIn("12. Asset lifecycle management", output.getvalue())
        history = output.getvalue().rsplit("View asset status history --", 1)[-1]
        self.assertIn("Safety check", history)
        self.assertIn("Under Maintenance", history)
        self.assertEqual(self.status(), HELD)
        row, = self.history()
        self.assertEqual(row["changed_by"], "42")
