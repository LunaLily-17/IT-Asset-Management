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


from wkpk1.test.blackbox.category_partition.frames import generated
from wkpk1.test.maintenance import db_json
from wkpk1.test.retirement import DISPOSAL


@generated(10,"lifecycle")
class LifecycleFrames(Lifecycle):
    def check_frame(self, frame):
        source,target = frame["Source"],frame["Target"]
        if frame["Work"]=="In Progress":
            self.add("In Progress")
        elif source==HELD:
            self.move(HELD)
        elif source=="Assigned":
            service.assign_asset(self.key,self.assignment,"42")
        elif source=="Retired":
            self.record()
        elif source=="Disposed":
            self.record(action="Dispose",**DISPOSAL)
        self.assertEqual(self.status(),source)
        before = self.history()
        # Active work blocks manual release even though both holds look alike.
        if (source,target) in {(AVAILABLE,HELD),(HELD,AVAILABLE)} and frame["Work"]=="None":
            self.move(target)
            db_json.load_db()
            self.assertEqual(self.status(),target)
            self.assertEqual(self.history()[-1]["previous_status"],source)
            self.assertEqual(len(self.history()),len(before)+1)
        else:
            self.reject(life.WorkflowConflict,self.move,target)
            self.assertEqual(self.history(),before)
