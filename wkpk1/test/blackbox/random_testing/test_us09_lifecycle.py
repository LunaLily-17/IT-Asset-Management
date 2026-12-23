from random import Random

from wkpk1.test.lifecycle import AVAILABLE, HELD, STATES, Lifecycle, life


class Sequences(Lifecycle):
    def test_seeded_requests(self):
        # Only accepted moves belong in history, even after repeated rejections.
        rng = Random(10)
        current = AVAILABLE
        expected = []
        for _ in range(50):
            target = rng.choice(STATES)
            if target == (HELD if current == AVAILABLE else AVAILABLE):
                self.move(target)
                expected.append(target)
                current = target
            else:
                self.reject(life.WorkflowConflict, self.move, target)
            self.assertEqual(self.status(), current)
        self.assertEqual([row["new_status"] for row in self.history()], expected)
