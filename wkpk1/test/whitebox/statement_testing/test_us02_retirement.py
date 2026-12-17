from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from database import db_json
from terminal.asset_manager import AssetManagerMenu
from wkpk1.test.retirement import Retirement, life


class History(Retirement):
    def test_terminal_history(self):
        menu = AssetManagerMenu({"user_id": "42"}, None)
        retire = [self.key, "Retire", "", "Old", "", "", ""]
        dispose = [self.key, "Dispose", "2025-01-02", "Waste", "A1", "Sold", "C1,C2", ""]
        output = StringIO()
        with patch("builtins.input", side_effect=retire + ["n"] + retire + ["y"] + dispose +
                   ["y", self.key]), redirect_stdout(output):
            menu.retire()
            self.assertEqual(life.get_disposal_records(self.key), [])
            menu.retire()
            self.assertEqual(life.get_disposal_records(self.key)[0]["action"], "Retire")
            menu.retire()
            menu.disposal_records()
        self.assertIn("Waste", output.getvalue())
        db = db_json.load_db()
        first, last = life.get_disposal_records(self.key)
        self.assertEqual(last["previous_status"], "Retired")
        self.assertEqual(last["evidence_references"], ["C1", "C2"])
        self.assertEqual(last["effective_date"], "2025-01-02")
        self.assertEqual(db["hardware_assets"][self.key]["status"], "Disposed")
        self.assertEqual([r["new_status"] for r in db["asset_status_history"].values()],
                         ["Retired", "Disposed"])
        for row, event in [(first, "ASSET_RETIRED"), (last, "ASSET_DISPOSED")]:
            audit, = [a for a in db["audit_logs"].values() if a["event_type"] == event]
            self.assertEqual((audit["performed_by"], audit["retirement_id"]), ("42", row["retirement_id"]))
