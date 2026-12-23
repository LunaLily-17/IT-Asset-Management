from copy import deepcopy
from inspect import getsource
from unittest.mock import patch

from wkpk1.test.asset_update import Update, db_json, life


class Mutations(Update):
    def test_change_detection(self):
        # The repeated edit exposes both missing and duplicate audit events.
        source = getsource(life.update_asset)
        for original, replacement in (("!= value", "== value"), ("if changed:", "if False:"),
                                      ("if changed:", "if True:")):
            with self.subTest(replacement=replacement):
                namespace = vars(life).copy()
                self.assertIn(original, source)
                exec(source.replace(original, replacement), namespace)
                with self.assertRaises(AssertionError):
                    self.check_edits(namespace["update_asset"])
        self.check_edits(life.update_asset)

    def check_edits(self, update):
        with patch.object(db_json, "DB", deepcopy(db_json.DB)), patch.object(db_json, "save_db"):
            result = update(self.hw, {"location": "Lab"}, "42")
            self.assertEqual(result["location"], "Lab")
            update(self.hw, {"location": "Lab"}, "42")
            self.assertEqual(len(self.events()), 1)
