from services import auth_service as auth
from tj158.test.accounts import PASSWORD
from tj158.test.lockout import START, Lockout


class Partitions(Lockout):
    def test_failures_below_threshold(self):
        self.assertEqual(self.fail(times=auth.MAX_FAILED_ATTEMPTS - 1), ["rejected"] * 4)
        self.assertIsNone(self.user("alex").locked_until)

    def test_locked_account_blocks_correct_password(self):
        self.fail(times=5)
        with self.assertRaises(auth.AccountLocked):
            self.login("alex", PASSWORD, self.after(5))
        self.assertIn("LOGIN_BLOCKED", [e[0] for e in self.audit_events])

    def test_lock_is_per_account(self):
        self.fail(times=5)
        self.assertEqual(self.result("franklin", PASSWORD, self.after(1)), "ok")

    def test_unknown_user_never_locks(self):
        for _ in range(6):
            self.assertEqual(self.result("ghost", "Wrong1234", START), "rejected")
