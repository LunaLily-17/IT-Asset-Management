from wkpk1.test.lifecycle import AVAILABLE, HELD, Lifecycle


class ReasonLengths(Lifecycle):
    def test_reason_boundaries(self):
        for size, target in [(1, HELD), (499, AVAILABLE), (500, HELD)]:
            self.move(target, "a" * size)
            self.assertEqual(self.history()[-1]["reason"], "a" * size)
        self.reject(ValueError, self.move, AVAILABLE, "a" * 501)
