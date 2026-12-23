from copy import deepcopy
from inspect import getsource
from unittest.mock import patch

from database import db_json
from wkpk1.test.lifecycle import AVAILABLE, HELD, Lifecycle, life


class GuardMutations(Lifecycle):
    def test_permitted_edges(self):
        self.assertTrue(life.is_transition_allowed(AVAILABLE, HELD))
        self.assertFalse(life.is_transition_allowed("Assigned", AVAILABLE))
        with patch.dict(life.ALLOWED_TRANSITIONS, {AVAILABLE: set(), "Assigned": {AVAILABLE}}):
            self.assertFalse(life.is_transition_allowed(AVAILABLE, HELD))
            self.assertTrue(life.is_transition_allowed("Assigned", AVAILABLE))

    def test_active_work_guards(self):
        # Hold the asset with live work so negating either guard wrongly permits release.
        self.add("In Progress")
        self.reject(life.WorkflowConflict, self.move, AVAILABLE)
        for old, new in [('current == "Under Maintenance"', 'current != "Under Maintenance"'),
                         ("and _has_work_in_progress", "and not _has_work_in_progress")]:
            source = getsource(life.change_lifecycle_status)
            self.assertIn(old, source)
            namespace = vars(life).copy()
            exec(source.replace(old, new), namespace)
            with patch.object(db_json, "DB", deepcopy(db_json.DB)), patch.object(db_json, "save_db"):
                result = namespace["change_lifecycle_status"](self.key, AVAILABLE, "Done", "42")
                self.assertEqual(result["status"], AVAILABLE)
