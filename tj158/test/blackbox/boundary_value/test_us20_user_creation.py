from pydantic import ValidationError

from models.system_admin_schema import UserCreate
from tj158.test.account_flows import CREATE, Flow, new_user_answers
from tj158.test.accounts import NEW_USER, REJECTED, CREATED, Accounts, rows


class Boundaries(Accounts):
    """#20 Password length, letter/digit rules and schema limits."""


def boundaries():
    for size in (0, 1, 6, 7, 8, 9, 20):
        password = ("a1" * 10)[:size]
        ok = size >= 8 and any(c.isalpha() for c in password) and any(c.isdigit() for c in password)
        yield f"password_{size}", dict(NEW_USER, password=password), CREATED if ok else REJECTED, None
    for field in ("username", "full_name", "email"):
        for value in ("", "   "):
            yield f"blank_{field}", dict(NEW_USER, **{field: value}), REJECTED, None
    for password in ("abcdefgh", "12345678", "Secur3\x00pass"):
        yield "password_rule", dict(NEW_USER, password=password), REJECTED, None
    yield "password_none", dict(NEW_USER, password=None), CREATED, None


rows(Boundaries, "BV", boundaries())


class Limits(Flow):
    def test_bv_schema_lengths(self):
        """SA20-BV-030 #20 BV UserCreate • username 3..50, full name 2..100, password 8..128."""
        for field, low, high in (("username", 3, 50), ("full_name", 2, 100), ("password", 8, 128)):
            unit = "a1" if field == "password" else "a"
            for size in (low, high):
                value = (unit * high)[:size]
                assert len(getattr(UserCreate(**dict(NEW_USER, **{field: value})), field)) == size
            for size in (low - 1, high + 1):
                with self.assertRaises(ValidationError):
                    UserCreate(**dict(NEW_USER, **{field: (unit * (high + 1))[:size]}))

    def test_bv_terminal_short_username(self):
        """SA20-BV-031 #20 BV terminal create • two-character username rejected, three accepted."""
        short = dict(NEW_USER, username="sa")
        good = dict(NEW_USER, username="sam")
        text = self.admin(*CREATE, *new_user_answers(short), *CREATE, *new_user_answers(good))
        self.assertIn("at least 3 characters", text)
        self.assertEqual(text.count("Created user"), 1)
        self.assertIsNone(self.user("sa"))
        self.assertIsNotNone(self.user("sam"))
