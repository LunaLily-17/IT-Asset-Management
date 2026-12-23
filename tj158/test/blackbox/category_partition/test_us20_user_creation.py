from tj158.test.account_flows import CREATE, Flow, new_user_answers
from tj158.test.accounts import NEW_USER, REJECTED, CREATED, Accounts, rows
from tj158.test.blackbox.category_partition.frames import generated


class Frames(Accounts):
    """#20 Each row is one hand-written combination of choices."""


@generated("creation")
class CreationFrames(Accounts):
    def check_frame(self, frame):
        data = dict(NEW_USER)
        expected, prior = CREATED, None
        if frame["Password"] == "No password":
            data["password"] = None
        if frame["Password"] == "Weak":
            data["password"] = "weakpass"
            expected = REJECTED
        if frame["Details"] == "Invalid email":
            data["email"] = "sam.example.com"
            expected = REJECTED
        if frame["Details"] == "Unknown role":
            data["role"] = "Manager"
            expected = REJECTED
        if frame["Details"] == "Blank name":
            data["full_name"] = " "
            expected = REJECTED
        if frame["Account"] == "Username taken":
            prior = dict(NEW_USER)
            expected = REJECTED
        if frame["Account"] == "Email taken":
            prior = dict(NEW_USER, username="other")
            expected = REJECTED
        self.check_creation(data, expected, prior)
        if prior:
            self.assertEqual(len(self.users.list_users()), 6)


class ChannelFrames(Flow):
    def test_cp_channels_terminal_and_service(self):
        """SA20-CP-009 #20 CP channels • the same account created in the terminal and rejected by the service as a duplicate."""
        self.admin(*CREATE, *new_user_answers(NEW_USER))
        self.assertIsNotNone(self.user("sam"))
        self.check_creation(dict(NEW_USER, username="SAM"), REJECTED)
        self.assertEqual(len(self.users.list_users()), 6)
