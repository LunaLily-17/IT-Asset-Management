"""Symbolic custody dates relative to the original handover."""

from datetime import timedelta
from z3 import Ints
from pydantic import ValidationError
from wkpk1.test.custody import ACTOR, START, assign, check_holder, db, inventory, life, transfer
from wkpk1.test.custody_paths import evidence, solve_dates


def test_return_transfer_tree(inventory):
    move, day, due = Ints("move day due")
    bounds = [move >= 0, move <= 1, day >= -1, day <= 1, due >= -1, due <= 1]
    leaves = {
        "return early": [move == 0, day < 0],
        "returned": [move == 0, day >= 0],
        "due early": [move == 1, due < day],
        "transfer early": [move == 1, due >= day, day < 0],
        "transferred": [move == 1, due >= day, day >= 0],
        # The constraints due >= day >= 0 rule out a due date before handover.
        "infeasible due before original handover": [move == 1, due >= day, day >= 0, due < 0],
    }
    key = inventory["Software"]
    assign(key)
    initial = db.DB_FILE_PATH.read_bytes()

    def replay(model):
        db.DB_FILE_PATH.write_bytes(initial)
        db.load_db()
        when = START + timedelta(days=model["day"])
        try:
            if model["move"]:
                transfer(key, when=when, due=START + timedelta(days=model["due"]))
                check_holder(key, "E2", "ASSET_TRANSFERRED")
                return "transferred"
            life.record_return(key, when, "Good", None, ACTOR)
            check_holder(key, None, "ASSET_RETURNED")
            return "returned"
        except ValidationError as exc:
            assert "Due date" in str(exc)
            result = "due early"
        except ValueError as exc:
            assert "assignment date" in str(exc)
            result = "transfer early" if model["move"] else "return early"
        assert db.DB_FILE_PATH.read_bytes() == initial
        check_holder(key, "E1", "ASSET_ASSIGNED")
        return result

    results = solve_dates(bounds, leaves, replay)
    assert [r["result"] for r in results] == ["sat"] * 5 + ["unsat"]
    evidence(6, "symbolic", results)
