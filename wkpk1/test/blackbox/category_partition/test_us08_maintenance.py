from wkpk1.test.maintenance import Maintenance, START


class Categories(Maintenance):
    def test_type_by_creation_state(self):
        for kind in ("Preventive", "Repair", "Upgrade", "Inspection"):
            for status in ("Scheduled", "In Progress", "Completed"):
                end = START if status == "Completed" else None
                record = self.add(status, maintenance_type=kind, completion_date=end)
                self.assertEqual((record["maintenance_type"], record["status"]), (kind, status))
                if status == "In Progress":
                    self.change(record, "Cancelled")
                self.assertEqual(self.status(), "Available")


from wkpk1.test.blackbox.category_partition.frames import generated
from wkpk1.test.maintenance import FLOW, db_json, life


@generated(9,"maintenance")
class RepairFrames(Maintenance):
    def check_frame(self, frame):
        hold, start, target = frame["Hold"],frame["Initial"],frame["Next"]
        if hold=="Manual":
            life.change_lifecycle_status(self.key,"Under Maintenance","Safety review","42")
        if hold=="Additional work":
            self.add("In Progress")
        if start=="Cancelled":
            row = self.change(self.add(maintenance_type=frame["Type"]),"Cancelled")
        else:
            row = self.add(start,maintenance_type=frame["Type"],
                           completion_date=START if start=="Completed" else None)
        self.assertEqual(row["maintenance_type"],frame["Type"])
        if target not in FLOW[start]:
            self.reject(life.WorkflowConflict,self.change,row,target)
            return
        updated = self.change(row,target)
        saved = db_json.load_db()["maintenance_records"][row["maintenance_id"]]
        self.assertEqual(saved,updated)
        self.assertEqual(saved["status"],target)
        # Closing this job cannot release a manual hold or another job still in progress.
        unavailable = hold!="None" or target=="In Progress"
        self.assertEqual(self.status(),"Under Maintenance" if unavailable else "Available",frame)
