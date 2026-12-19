"""Handwritten seeded transfer sequence with a reference holder and date."""

from random import Random
from datetime import timedelta
from wkpk1.test.custody import menu_session
from wkpk1.test.custody import (
    START,
    assets,
    assign,
    check_holder,
    inventory,
    transfer,
    unchanged,
)


def test_random_custody_sequence(inventory):
    rng = Random(605)
    key = inventory["Hardware"]
    assign(key)
    holder, day = "E1", START
    for _ in range(20):
        target = rng.choice(["E1", "E2", "E3"])
        when = day + timedelta(days=rng.randrange(-1, 3))
        if target == holder:
            with unchanged(assets.AssetAssignmentConflict):
                transfer(key, target, when)
        elif target == "E3":
            with unchanged(assets.EmployeeNotEligible):
                transfer(key, target, when)
        elif when < day:
            with unchanged(ValueError):
                transfer(key, target, when)
        else:
            text = menu_session(["4", key, target, str(when), "", "", ""])
            assert "Transferred" in text
            holder, day = target, when
            check_holder(key, holder, "ASSET_TRANSFERRED")
    condition = rng.choice(["Good", "Fair", "Poor", "Damaged"])
    assert "Return recorded" in menu_session(["3", key, str(day), condition, ""])
    check_holder(key, None, "ASSET_RETURNED")
    assert assets.get_asset(key)["status"] == (
        "Available" if condition in ("Fair", "Good") else "Under Maintenance"
    )
