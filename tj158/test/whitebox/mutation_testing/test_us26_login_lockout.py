from services import auth_service as auth
from tj158.test.lockout import START, Lockout


class MutationOracles(Lockout):
    def test_threshold_is_five(self):
        """#26 Changing >= to > in the lockout check would lock on the sixth failure."""
        self.assertEqual(auth.MAX_FAILED_ATTEMPTS, 5)
        self.assertEqual(self.fail(times=5)[-1], "locked")

    def test_lock_duration(self):
        from datetime import datetime, timedelta

        self.fail(times=5)
        locked_until = datetime.fromisoformat(self.user("alex").locked_until)
        self.assertEqual(locked_until - START, timedelta(minutes=15))
