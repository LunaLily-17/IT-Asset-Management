from wkpk1.test.maintenance import Maintenance, START


class Limits(Maintenance):
    def test_text(self):
        for length in (1, 999, 1000):
            text = "x" * length
            record = self.add(description=text)
            self.assertEqual(record["description"], text)
            self.assertEqual(self.change(record, "Cancelled", notes=text)["notes"][0]["note"], text)
        self.reject(ValueError, self.add, description="x" * 1001)
        self.reject(ValueError, self.change, self.add(), "Cancelled", notes="x" * 1001)

    def test_cost(self):
        self.reject(ValueError, self.add, cost=-0.01)
        for amount in (0, 0.01):
            self.assertEqual(self.add(cost=amount)["cost"], amount)

    def test_completion_dates(self):
        # Both creation and completion allow the start day itself, even on 29 February.
        self.reject(ValueError, self.add, "Completed", completion_date="2024-02-28")
        self.reject(ValueError, self.change, self.add(), "Completed", completion_date="2024-02-28")
        for end in (START, "2024-03-01"):
            self.assertEqual(self.add("Completed", completion_date=end)["completion_date"], end)
            self.assertEqual(self.change(self.add(), "Completed", completion_date=end)["completion_date"], end)
