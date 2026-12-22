"""Shared helpers for login authentication (#25)."""

from services import auth_service as auth
from tj158.test.accounts import PASSWORD, Accounts

GENERIC = auth.GENERIC_LOGIN_ERROR


def outcome(users, username, password, now=None):
    """Return 'ok', 'locked' or 'rejected' for one login attempt."""
    try:
        auth.authenticate(users, username, password, now)
    except auth.AccountLocked:
        return "locked"
    except auth.AuthenticationError:
        return "rejected"
    return "ok"


class Authentication(Accounts):
    def login(self, username, password, now=None):
        return auth.authenticate(self.users, username, password, now)

    def result(self, username, password, now=None):
        return outcome(self.users, username, password, now)
