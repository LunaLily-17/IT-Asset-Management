from wkpk1.test.lifecycle import AVAILABLE, HELD, Lifecycle, life
from wkpk1.test.maintenance import START, service


class MaintenancePartitions(Lifecycle):
    def test_inactive_work_and_allocation(self):
        self.move(HELD)
        self.reject(service.AssetAssignmentConflict, service.assign_asset, self.key, self.assignment, "42")
        self.add("Completed", completion_date=START)
        self.add("Scheduled")
        self.change(self.add(), "Cancelled")
        self.assertEqual(self.status(), HELD)
        self.move(AVAILABLE)
        service.assign_asset(self.key, self.assignment, "42")
        self.assertEqual(self.status(), "Assigned")

    def test_unsupported_targets(self):
        for target in ("Assigned", "Retired", "Disposed", "Lost", "Unknown", ""):
            self.reject(life.WorkflowConflict, self.move, target)
        self.reject(life.WorkflowConflict, self.move, AVAILABLE)
        self.move(HELD)
        self.reject(life.WorkflowConflict, self.move, HELD)
