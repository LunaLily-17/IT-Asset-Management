"""Shared helpers for deactivating user accounts (#22)."""

from services import auth_service
from tj158.test.accounts import Accounts


class Deactivation(Accounts):
    def setUp(self):
        super().setUp()
        self.key = self.user_id("alex")

    def deactivate(self, user_id=None):
        return self.users.deactivate_user(self.key if user_id is None else user_id, performed_by="1")

    def can_login(self, username, password):
        try:
            auth_service.authenticate(self.users, username, password)
        except auth_service.AuthenticationError:
            return False
        return True
