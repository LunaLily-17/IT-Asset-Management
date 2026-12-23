from wkpk1.test.maintenance import Maintenance, life

AVAILABLE = "Available"
HELD = "Under Maintenance"
STATES = (AVAILABLE, HELD, "Assigned", "Retired", "Disposed", "Unknown")
PERMITTED = {(AVAILABLE, HELD), (HELD, AVAILABLE)}


class Lifecycle(Maintenance):
    def move(self, target, reason="Inspection", actor="42", key=None):
        return life.change_lifecycle_status(key or self.key, target, reason, actor)

    def history(self):
        return life.get_status_history(self.key)
