"""Reverse assignment guard prefixes from a successful allocation."""

from z3 import Int
from wkpk1.test.custody import assets, assign, check_holder, db, inventory
from wkpk1.test.custody_paths import evidence, explore


def test_assignment_guards(inventory):
    # Domain encodes a single changed precondition per replay.
    case = Int("case")
    guards = [
        (212, 213, case == 1),
        (220, 221, case == 2),
        (229, 230, case == 3),
        (234, 235, case == 4),
        (240, 244, case == 5),
    ]
    original = db.DB_FILE_PATH.read_bytes()

    def execute(value):
        db.DB_FILE_PATH.write_bytes(original)
        db.load_db()
        key = inventory["Missing" if value == 2 else "Hardware"]
        if value == 5:
            assets.find_assignment_asset(key)["status"] = "Under Maintenance"
            db.save_db()
        before = db.DB_FILE_PATH.read_bytes()
        try:
            assign(key, {3: "unknown", 4: "E3"}.get(value, "E1"), actor="" if value == 1 else "42")
        except (
            PermissionError,
            assets.AssetAssignmentNotFound,
            assets.EmployeeNotFound,
            assets.EmployeeNotEligible,
            assets.AssetAssignmentConflict,
        ) as exc:
            assert db.DB_FILE_PATH.read_bytes() == before
            return type(exc).__name__
        check_holder(key, "E1", "ASSET_ASSIGNED")
        return "assigned"

    traces = explore(assets.assign_asset, case, 0, [case >= 0, case <= 5], guards, execute)
    assert {t["inputs"]: t["observed"] for t in traces} == {
        0: "assigned",
        1: "PermissionError",
        2: "AssetAssignmentNotFound",
        3: "EmployeeNotFound",
        4: "EmployeeNotEligible",
        5: "AssetAssignmentConflict",
    }
    evidence(5, "concolic", traces)
