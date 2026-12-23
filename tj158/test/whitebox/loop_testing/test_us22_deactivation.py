from tj158.test.accounts import PASSWORD
from tj158.test.deactivation import Deactivation


class Loops(Deactivation):
    def test_deactivate_every_account(self):
        for user in list(self.users.list_users()):
            self.deactivate(user.user_id)
        self.assertTrue(all(not u.active for u in self.users.list_users()))
        self.assertFalse(any(self.can_login(u.username, PASSWORD) for u in self.users.list_users()))
