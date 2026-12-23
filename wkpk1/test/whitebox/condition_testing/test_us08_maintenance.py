from wkpk1.test.maintenance import FLOW, Maintenance, START, life, service


class Decisions(Maintenance):
    def test_transition_table(self):
        for source, allowed in FLOW.items():
            for target in FLOW:
                with self.subTest(source=source, target=target):
                    if source == "Cancelled":
                        row = self.change(self.add(), "Cancelled")
                    elif source == "Completed":
                        row = self.add(source, completion_date=START)
                    else:
                        row = self.add(source)
                    if target in allowed:
                        self.assertEqual(self.change(row, target)["status"], target)
                    else:
                        # Scheduled fails validation before the workflow checks the
                        # transition.
                        error = ValueError if target == "Scheduled" else life.WorkflowConflict
                        self.reject(error, self.change, row, target)

    def test_return_before_work(self):
        service.assign_asset(self.key, self.assignment, "42")
        self.reject(life.WorkflowConflict, self.add, "In Progress")
        row = self.add()
        self.reject(life.WorkflowConflict, self.change, row, "In Progress", notes="Blocked")
        self.assertEqual(self.status(), "Assigned")
        life.record_return(self.key, None, "Damaged", None, "42")
        self.change(row, "Cancelled")
        self.assertEqual(self.status(), "Under Maintenance")
        self.change(self.add("In Progress"), "Completed")
        self.assertEqual(self.status(), "Available")
