from tj158.test.blackbox.category_partition.frames import generated
from tj158.test.roles import Roles


@generated("roles")
class RoleFrames(Roles):
    def check_frame(self, frame):
        role = {"Different": "Auditor", "Same": "Employee", "Unknown": "Manager"}[frame["Role"]]
        if frame["Account"] == "Missing":
            with self.unchanged(LookupError):
                self.users.assign_role(77, role)
            return
        if frame["Account"] == "Inactive":
            self.users.deactivate_user(self.user_id("franklin"))
            with self.unchanged(ValueError):
                self.assign("franklin", role)
            return
        if frame["Role"] == "Unknown":
            with self.unchanged(ValueError):
                self.assign("franklin", role)
            return
        changed = self.assign("franklin", role)
        self.assertEqual(changed.role, role)
        event = self.events("USER_ROLE_ASSIGNED")[-1][2]
        self.assertEqual((event["previous_role"], event["new_role"]), ("Employee", role))
