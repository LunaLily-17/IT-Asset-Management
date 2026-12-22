from tj158.test.accounts import PASSWORD
from tj158.test.lockout import Lockout


class Partitions(Lockout):
    def test_counter_and_lock(self):
        """#26 Failed attempts are counted, then the account is locked."""
        self.fail(times=2)
        self.assertEqual(self.user("alex").failed_login_attempts, 2)
        self.fail(times=3)
        self.assertEqual(self.locked_names(), ["alex"])
        self.assertEqual(self.result("alex", PASSWORD, self.after(1)), "locked")

    def test_admin_unlock_is_recovery_path(self):
        self.fail(times=5)
        self.users.unlock_user(self.user_id("alex"), performed_by="1")
        self.assertEqual(self.locked_names(), [])
        self.assertEqual(self.result("alex", PASSWORD, self.after(1)), "ok")
        self.assertEqual(self.events("USER_UNLOCKED")[-1][2]["target_user_id"], self.user_id("alex"))

    def test_password_reset_unlocks(self):
        self.fail(times=5)
        self.users.set_password(self.user_id("alex"), "Newpass123", performed_by="1")
        self.assertEqual(self.result("alex", "Newpass123", self.after(1)), "ok")
