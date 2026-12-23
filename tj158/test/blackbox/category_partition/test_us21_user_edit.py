from tj158.test.account_edit import Edit
from tj158.test.blackbox.category_partition.frames import generated


@generated("edit")
class EditFrames(Edit):
    def check_frame(self, frame):
        if frame["Target"] == "Missing":
            self.reject_edit(LookupError, 99, "nobody", "Nobody", "n@example.com", "Employee")
            return
        changes = {}
        if frame["Change"] == "Name":
            changes["full_name"] = "Alex M Morgan"
        elif frame["Change"] == "Username":
            changes["username"] = "alex.m"
        else:
            changes["email"] = "alex.m@example.com"
        conflict = frame["Conflict"]
        if conflict == "Username taken":
            changes["username"] = "FRANKLIN"
        elif conflict == "Email taken":
            changes["email"] = "franklin@example.com"
        elif conflict == "Invalid email":
            changes["email"] = "alex.example.com"
        if conflict != "None":
            user = self.target
            values = dict(username=user.username, full_name=user.full_name, email=user.email, role=user.role)
            values.update(changes)
            self.reject_edit(ValueError, user.user_id, *values.values())
            return
        updated = self.edit(**changes)
        for key, value in changes.items():
            self.assertEqual(getattr(updated, key), value)
        self.assertEqual(self.events("USER_UPDATED")[-1][2]["target_user_id"], updated.user_id)
