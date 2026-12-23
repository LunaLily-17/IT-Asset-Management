from tj158.test.account_flows import Flow
from tj158.test.accounts import PASSWORD
from tj158.test.authentication import Authentication


class Loops(Authentication, Flow):
    def test_login_loop_retries(self):
        """#25 The login loop repeats after blank, wrong and unknown attempts."""
        _, text = self.session("tino", "Wrong1234", "nobody", PASSWORD, *("tino", PASSWORD), "0", "x", login=("",))
        self.assertIn("Please enter your username", text)
        self.assertEqual(text.count("Invalid username or password."), 2)
        self.assertIn("Welcome, Tino Joseph", text)

    def test_repeated_logins(self):
        for _ in range(3):
            self.login("win", PASSWORD)
        self.assertEqual(len(self.events("LOGIN_SUCCEEDED")), 3)
