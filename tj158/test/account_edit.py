"""Shared helpers for editing user accounts (#21)."""

from tj158.test.accounts import Accounts


class Edit(Accounts):
    def setUp(self):
        super().setUp()
        self.target = self.user("alex")

    def edit(self, **changes):
        user = self.target
        values = dict(
            username=user.username, full_name=user.full_name, email=user.email, role=user.role
        )
        values.update(changes)
        return self.users.update_user(
            user.user_id, values["username"], values["full_name"], values["email"],
            values["role"], performed_by="1",
        )

    def reject_edit(self, error, user_id, *values):
        before = self.snapshot()
        with self.assertRaises(error):
            self.users.update_user(user_id, *values, performed_by="1")
        self.assert_unchanged(before)
