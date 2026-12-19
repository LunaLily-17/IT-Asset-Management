"""Reverse recipient guards using observed lines in the production validator."""

from z3 import Int
from wkpk1.test.custody import assets, assign, check_holder, db, inventory, life, transfer
from wkpk1.test.custody_paths import evidence, explore


def test_recipient_paths(inventory):
    code = Int("recipient")
    guards = [(144, 145, code == 1), (147, 148, code == 2), (149, 150, code == 3)]
    key = inventory["Hardware"]
    assign(key)
    original = db.DB_FILE_PATH.read_bytes()

    def execute(value):
        db.DB_FILE_PATH.write_bytes(original)
        db.load_db()
        try:
            transfer(key, ["E2", "E1", "missing", "E3"][value])
        except (
            assets.AssetAssignmentConflict,
            assets.EmployeeNotFound,
            assets.EmployeeNotEligible,
        ) as exc:
            assert db.DB_FILE_PATH.read_bytes() == original
            check_holder(key, "E1", "ASSET_ASSIGNED")
            return type(exc).__name__
        check_holder(key, "E2", "ASSET_TRANSFERRED")
        return "transferred"

    traces = explore(life._check_transfer_target, code, 0, [code >= 0, code <= 3], guards, execute)
    assert {t["inputs"]: t["observed"] for t in traces} == {
        0: "transferred",
        1: "AssetAssignmentConflict",
        2: "EmployeeNotFound",
        3: "EmployeeNotEligible",
    }
    evidence(6, "concolic", traces)
