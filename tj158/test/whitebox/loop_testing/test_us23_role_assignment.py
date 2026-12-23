from services.user_service import VALID_ROLES
from tj158.test.roles import Roles


class Loops(Roles):
    def test_cycle_through_roles(self):
        for role in sorted(VALID_ROLES) * 2:
            self.assign("franklin", role)
        self.assertEqual(len(self.events("USER_ROLE_ASSIGNED")), 8)
