from unittest.mock import patch

from wkpk1.test.maintenance import Maintenance, life


class TransitionMutants(Maintenance):
    def test_forbidden_edges(self):
        # Adding a forbidden edge lets a closed job restart.
        for source in ("Completed", "Cancelled"):
            record = self.change(self.add(), source)
            self.reject(life.WorkflowConflict, self.change, record, "In Progress")
            with patch.dict(life.MAINTENANCE_FLOW, {source: {"In Progress"}}):
                mutated = self.change(record, "In Progress")
                self.assertEqual(mutated["status"], "In Progress")
            self.change(mutated, "Cancelled")
