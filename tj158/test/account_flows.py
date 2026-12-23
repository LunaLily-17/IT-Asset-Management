"""Helpers that type answers into the real System Admin terminal."""

from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from terminal import app
from tj158.test.accounts import PASSWORD, Accounts


def new_user_answers(data):
    """Answers for User accounts > Create a user account."""
    password = data.get("password", "")
    return [
        str(data.get("username", "")),
        str(data.get("full_name", "")),
        str(data.get("email", "")),
        str(data.get("role", "")),
        str(data.get("employee_id") or ""),
        password,
        password,
    ]


class Flow(Accounts):
    def session(self, *answers, login=("tino", PASSWORD)):
        """Run the whole terminal app: log in, type the answers, then stop."""
        feed = iter([*login, *answers])

        def fake_input(prompt=""):
            print(prompt, end="")
            try:
                return next(feed)
            except StopIteration:
                raise EOFError from None

        stream = StringIO()
        with patch("builtins.input", side_effect=fake_input), redirect_stdout(stream):
            code = app.main()
        text = stream.getvalue()
        self.assertNotIn("Something went wrong", text)
        self.trace.append(
            dict(
                answers=list(answers),
                output=[
                    line.strip()
                    for line in text.splitlines()
                    if line.strip().startswith(
                        ("Error:", "Cancelled.", "Created ", "Saved ", "Backup ", "Restored ")
                    )
                ],
            )
        )
        return code, text

    def admin(self, *answers, **options):
        return self.session(*answers, **options)[1]


# Admin main menu: 1 User accounts, 2 Login security, 3 Roles, 4 Reference data, 5 Backup
CREATE = ["1", "4"]
EDIT = ["1", "5"]
DEACTIVATE = ["1", "6"]
ASSIGN_ROLE = ["1", "7"]
RESET_PASSWORD = ["1", "8"]
