"""Follow assignment history across multiple transfers and ID retries."""

from uuid import UUID
import pytest
from wkpk1.test.custody import ACTOR, START, assets, assign, db, inventory, life, transfer


@pytest.mark.parametrize("count", [0, 1, 2, 5])
def test_active_record_after_closed_rows(inventory, count):
    key = inventory["Software"]
    assert assets.find_active_assignment(key) is None
    current = assign(key)
    for step in range(count):
        result = transfer(key, "E2" if step % 2 == 0 else "E1")
        assert result["closed_assignment"]["assignment_id"] == current["assignment_id"]
        current = result["new_assignment"]
        assert assets.find_active_assignment(key) == current
    life.record_return(key, START, "Good", None, ACTOR)
    assert len(db.load_db()["asset_assignments"]) == count + 1
    assert assets.find_active_assignment(key) is None


@pytest.mark.parametrize("collisions", [0, 1, 2, 4])
def test_history_id_retries(inventory, monkeypatch, collisions):
    key = inventory["Hardware"]
    assign(key)
    values = [UUID(int=i << 80) for i in range(collisions + 1)]
    history = db.DB["asset_status_history"]
    for value in values[:-1]:
        history["HIS-" + value.hex[:12].upper()] = {"asset_id": "prior"}
    # Only UUID generation is controlled so real collision handling runs.
    monkeypatch.setattr(life, "uuid4", iter(values).__next__)
    life.record_return(key, START, "Good", None, ACTOR)
    saved = db.load_db()["asset_status_history"]
    assert len(saved) == collisions + 1
    assert saved["HIS-" + values[-1].hex[:12].upper()]["asset_id"] == key


def test_employee_table_and_category_lists(inventory):
    from wkpk1.test.custody import menu_session

    # A legacy employee row can contain list and Boolean display values.
    db.DB["employees"]["E2"].update(full_name=["Team", "Member"], department=True)
    for category in ("Hardware", "Software"):
        key = inventory[category]
        assert [r["asset_id"] for r in assets.list_assets(category)] == [key]
        assign(key)
    text = menu_session(["4", "2", "E2", "", "", "", "", "3", "2", "", "Fair", ""])
    assert "Team, Member" in text and "yes" in text
    db.load_db()
    assert assets.find_active_assignment(inventory["Software"]) is None
    assert assets.find_active_assignment(inventory["Hardware"])["employee_id"] == "E1"
