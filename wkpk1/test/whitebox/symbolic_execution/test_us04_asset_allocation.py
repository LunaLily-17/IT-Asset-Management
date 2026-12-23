"""Symbolic date tree for explicit assignment dates and optional due dates."""

from datetime import timedelta
from z3 import Ints
from pydantic import ValidationError
from wkpk1.test.custody import START, assign, assets, check_holder, db, inventory, unchanged
from wkpk1.test.custody_paths import evidence, solve_dates


def test_assignment_date_tree(inventory):
    has_due, delta = Ints("has_due delta")
    bounds = [has_due >= 0, has_due <= 1, delta >= -1, delta <= 1]
    leaves = {
        "optional": [has_due == 0],
        "early": [has_due == 1, delta < 0],
        "accepted": [has_due == 1, delta >= 0],
        "infeasible service rejection after explicit validation": [
            has_due == 1,
            delta >= 0,
            delta < 0,
        ],
    }
    initial = db.DB_FILE_PATH.read_bytes()

    def replay(model):
        db.DB_FILE_PATH.write_bytes(initial)
        db.load_db()
        key = inventory["Hardware"]
        due = START + timedelta(days=model["delta"]) if model["has_due"] else None
        try:
            row = assign(key, due=due)
        except ValidationError:
            assert db.DB_FILE_PATH.read_bytes() == initial
            assert assets.find_active_assignment(key) is None
            return "early"
        check_holder(key, "E1", "ASSET_ASSIGNED")
        assert row["due_date"] == (due.isoformat() if due else None)
        return "optional" if row["due_date"] is None else "accepted"

    results = solve_dates(bounds, leaves, replay)
    assert [r["result"] for r in results] == ["sat", "sat", "sat", "unsat"]
    evidence(5, "symbolic", results)
