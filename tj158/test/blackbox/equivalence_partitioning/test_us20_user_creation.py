from tj158.test.account_flows import CREATE, Flow, new_user_answers
from tj158.test.accounts import NEW_USER, REJECTED, CREATED, Accounts, rows


class Partitions(Accounts):
    """#20 Groups of inputs: valid, blank, badly written, not allowed, and already used."""


def partitions():
    for role in ("Asset Manager", "Employee", "Auditor", "System Administrator"):
        yield "role_" + role.split()[0].lower(), dict(NEW_USER, role=role), CREATED, None
    for field in ("username", "full_name", "email", "role"):
        yield "missing_" + field, {k: v for k, v in NEW_USER.items() if k != field}, REJECTED, None
        yield "blank_" + field, dict(NEW_USER, **{field: "   "}), REJECTED, None
    for email in ("sam", "sam@", "sam@example", "sam example@test.com"):
        yield "bad_email", dict(NEW_USER, email=email), REJECTED, None
    yield "unknown_role", dict(NEW_USER, role="Manager"), REJECTED, None
    yield "duplicate_username", dict(NEW_USER, username=" Alex "), REJECTED, None
    yield "duplicate_email", dict(NEW_USER, email="ALEX@EXAMPLE.COM"), REJECTED, None
    yield "padded_values", dict(NEW_USER, username=" sam ", email=" sam@example.com "), CREATED, None
    yield "no_password", dict(NEW_USER, password=None), CREATED, None
    yield "control_character_password", dict(NEW_USER, password="Secur3\tpass"), REJECTED, None


rows(Partitions, "EP", partitions())


class Channels(Flow):
    def test_ep_terminal_duplicate_email(self):
        """SA20-EP-030 #20 EP terminal create • duplicate email is reported and nothing is saved."""
        text = self.admin(*CREATE, *new_user_answers(dict(NEW_USER, email="win@example.com")))
        self.assertIn("email address is already in use", text)
        self.assertIsNone(self.user("sam"))

    def test_ep_service_without_password(self):
        record = self.check_creation(dict(NEW_USER, password=None), CREATED)
        self.assertIsNone(record.password_hash)
