from tj158.test.account_flows import DEACTIVATE, Flow
from tj158.test.deactivation import Deactivation


class Statements(Deactivation, Flow):
    def test_st_001_deactivate_through_menu(self):
        text = self.admin(*DEACTIVATE, "3", "yes")
        self.assertIn("franklin is now inactive and can no longer log in.", text)
        self.assertFalse(self.user("franklin").active)

    def test_st_002_service_deactivate(self):
        self.assertFalse(self.deactivate().active)
        self.assertEqual(len(self.stored_users()), 5)
