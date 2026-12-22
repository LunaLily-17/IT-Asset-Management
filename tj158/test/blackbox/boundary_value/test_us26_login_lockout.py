from tj158.test.accounts import PASSWORD
from tj158.test.lockout import Lockout


class Limits(Lockout):
    def test_fourth_and_fifth_failure(self):
        """#26 Four failures keep the account open, the fifth locks it."""
        self.assertEqual(self.fail(times=4), ["rejected"] * 4)
        self.assertEqual(self.locked_names(), [])
        self.assertEqual(self.fail(times=1), ["locked"])
        self.assertEqual(self.locked_names(), ["alex"])

    def test_lock_expires_after_fifteen_minutes(self):
        self.fail(times=5)
        self.assertEqual(self.result("alex", PASSWORD, self.after(14)), "locked")
        self.assertEqual(self.result("alex", PASSWORD, self.after(15)), "ok")
        self.assertEqual(self.locked_names(self.after(15)), [])

    def test_locked_listing_boundary(self):
        self.fail(times=5)
        self.assertEqual(self.locked_names(self.after(0)), ["alex"])
