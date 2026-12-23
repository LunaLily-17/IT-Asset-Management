"""Handwritten seeded sampling, independent of the archived Pynguin output."""

from random import Random
from datetime import timedelta
from wkpk1.test.custody import menu_session
from wkpk1.test.custody import START, assets, assign, check_holder, inventory, unchanged


def test_sample_employee_and_due_dates(inventory):
    rng = Random(504)
    for key in (inventory["Hardware"], inventory["Software"]):
        for _ in range(12):
            target = rng.choice(["E1", "E2", "E3", "missing"])
            due = START + timedelta(days=rng.randrange(-5, 6))
            holder = assets.find_assignment_asset(key).get("assigned_employee_id")
            error = {"missing": assets.EmployeeNotFound, "E3": assets.EmployeeNotEligible}.get(
                target
            )
            # Early dates fail before employee eligibility or custody is checked.
            if due < START:
                error = ValueError
            elif not error and holder:
                error = assets.AssetAssignmentConflict
            if error:
                with unchanged(error):
                    assign(key, target, due)
            else:
                notes = "".join(rng.choices("ab12", k=12))
                text = menu_session(["1", key, target, str(START), str(due), "", notes, "2", key])
                assert notes in text and "Assigned " in text
                check_holder(key, target, "ASSET_ASSIGNED")
