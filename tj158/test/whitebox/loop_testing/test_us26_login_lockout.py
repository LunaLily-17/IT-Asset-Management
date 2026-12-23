from tj158.test.lockout import Lockout


class Loops(Lockout):
    def test_counter_growth(self):
        """#26 Each failed attempt adds one until the fifth locks the account."""
        for expected in (1, 2, 3, 4):
            self.fail(times=1)
            self.assertEqual(self.user("alex").failed_login_attempts, expected)
        self.assertEqual(self.fail(times=1), ["locked"])

    def test_locked_listing_over_all_users(self):
        for name in ("tino", "rohit"):
            self.fail(username=name, times=5)
        self.assertEqual(self.locked_names(), ["rohit", "tino"])
