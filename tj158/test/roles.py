"""Shared helpers for role assignment (#23) and role permissions."""

from contextlib import contextmanager

import pytest

from services import system_admin_service as admin
from tj158.test.accounts import Accounts


class Roles(Accounts):
    def assign(self, username, role):
        return self.users.assign_role(self.user_id(username), role, performed_by="1")

    @contextmanager
    def unchanged(self, error):
        before = self.snapshot()
        with pytest.raises(error):
            yield
        self.assert_unchanged(before)
