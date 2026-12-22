from random import Random

from services import auth_service as auth
from tj158.test.accounts import PASSWORD
from tj158.test.lockout import START, Lockout


class RandomLockout(Lockout):
    def test_random_failure_sequences(self):
        """#26 Random runs of failures lock only when they reach the threshold without a success."""
        rng = Random(26)
        for _ in range(15):
            self.users.unlock_user(self.user_id("alex"))
            streak = 0
            for _ in range(8):
                if rng.random() < 0.3 and streak < auth.MAX_FAILED_ATTEMPTS:
                    self.assertEqual(self.result("alex", PASSWORD, START), "ok")
                    streak = 0
                    continue
                result = self.fail(times=1)[0]
                if streak >= auth.MAX_FAILED_ATTEMPTS:
                    self.assertEqual(result, "locked")
                    continue
                streak += 1
                self.assertEqual(result, "locked" if streak == auth.MAX_FAILED_ATTEMPTS else "rejected")
