from random import Random

from wkpk1.test.maintenance import FLOW, Maintenance, life


class Sequences(Maintenance):
    def test_seeded_interleavings(self):
        # Check all jobs after each step. Another repair may still be active.
        rng = Random(9)
        records = [self.add() for _ in range(12)]
        while pending := [i for i, row in enumerate(records) if FLOW[row["status"]]]:
            index = rng.choice(pending)
            target = rng.choice(FLOW[records[index]["status"]])
            records[index] = self.change(records[index], target)
            self.assertEqual(records[index]["status"], target)
            active = any(r["status"] == "In Progress" for r in records)
            self.assertEqual(self.status(), "Under Maintenance" if active else "Available")
        self.assertEqual(len(life.get_maintenance_history(self.key)), 12)
