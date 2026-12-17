from wkpk1.test.lifecycle import AVAILABLE, HELD, Lifecycle, life
from wkpk1.test.maintenance import db_json


class History(Lifecycle):
    def test_chronology_and_isolation(self):
        self.assertEqual(self.history(), [])
        self.move(HELD)
        first, = self.history()
        self.move(HELD, key=self.other)
        self.move(AVAILABLE)
        rows = db_json.DB["asset_status_history"]
        db_json.DB["asset_status_history"] = dict(reversed(rows.items()))
        db_json.save_db()
        db_json.load_db()
        history = self.history()
        self.assertEqual(history[0], first)
        self.assertEqual([h["new_status"] for h in history], [HELD, AVAILABLE])
        self.assertLessEqual(history[0]["changed_at"], history[1]["changed_at"])
        history[0]["reason"] = "Changed externally"
        self.assertEqual(self.history()[0], first)
        self.assertEqual(len(life.get_status_history(self.other)), 1)

    def test_multiple_active_records(self):
        self.add("In Progress", key=self.other)
        self.add()
        first = self.add("In Progress")
        second = self.add("In Progress")
        self.reject(life.WorkflowConflict, self.move, AVAILABLE)
        self.change(first, "Completed")
        self.reject(life.WorkflowConflict, self.move, AVAILABLE)
        self.change(second, "Cancelled")
        self.assertEqual(self.status(), AVAILABLE)
        self.assertEqual([row["source"] for row in self.history()], ["maintenance", "maintenance"])
        self.move(HELD)
        self.move(AVAILABLE)
        self.assertEqual(self.status(), AVAILABLE)
