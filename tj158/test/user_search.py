"""Shared helpers for viewing and searching user accounts (#24)."""

from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from terminal.admin import AdminMenu
from terminal.ui import Logout
from tj158.test.accounts import Accounts


def names(found):
    return sorted(user.username for user in found)


class Search(Accounts):
    def find(self, **filters):
        return self.users.search_users(**filters)

    def menu(self, *answers):
        """Run the System Admin menu directly and save what it prints."""
        session = {"user_id": "1", "username": "tino", "full_name": "Tino Joseph",
                   "role": "System Administrator", "employee_id": None}
        output = StringIO()
        with patch("builtins.input", side_effect=[*answers, "0", "0"]), redirect_stdout(
            output
        ), self.assertRaises(Logout):
            AdminMenu(session, self.users).run()
        text = output.getvalue()
        self.assertNotIn("Something went wrong", text)
        return text
