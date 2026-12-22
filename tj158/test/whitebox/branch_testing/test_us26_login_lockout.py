from services import auth_service as auth
from tj158.test.accounts import PASSWORD
from tj158.test.lockout import Lockout


class Branches(Lockout):
    def test_br_001_lock_event_recorded(self):
        self.fail(times=5)
        self.assertIn("ACCOUNT_LOCKED", [e[0] for e in self.audit_events])
        self.assertEqual(self.user("alex").failed_login_attempts, 0)

    def test_br_002_expired_lock_allows_login(self):
        self.fail(times=5)
        user, _, _ = self.login("alex", PASSWORD, self.after(16))
        self.assertIsNone(user.locked_until)

    def test_br_003_unlock_unknown_user(self):
        with self.assertRaises(LookupError):
            self.users.unlock_user(88)

    def test_br_004_set_password_unknown_or_weak(self):
        with self.assertRaises(LookupError):
            self.users.set_password(88, "Newpass123")
        with self.assertRaises(ValueError):
            self.users.set_password(4, "weak")
        self.assertEqual(auth.LOCKOUT_MINUTES, 15)
