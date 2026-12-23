"""Observe zero, one, two and multiple records examined by active lookup."""

import pytest
from wkpk1.test.custody import assets, db, inventory


@pytest.mark.parametrize(
    "size,match", [(0, None), (1, None), (1, 0), (2, 1), (5, 0), (5, 3), (5, None)]
)
def test_active_scan(inventory, size, match):
    # A hit stops at the matching row. A miss must exhaust the scan.
    visited = []

    class Observed(dict):
        def __getitem__(self, field):
            if field == "asset_id":
                visited.append(self["index"])
            return super().__getitem__(field)

    key = inventory["Hardware"]
    rows = db.DB["asset_assignments"]
    for index in range(size):
        rows[index] = Observed(
            index=index,
            asset_id=key if index % 2 or index == match else "other",
            status="Active" if index == match else "Returned",
        )
    assert assets.find_active_assignment(key) is rows.get(match)
    assert visited == list(range(size if match is None else match + 1))


def test_collection_search_and_filters(inventory):
    for category in ("Hardware", "Software"):
        key = inventory[category]
        assert assets.find_assignment_asset(key) == assets.list_assets(category)[0]
    assert assets.find_assignment_asset("absent") is None


@pytest.mark.parametrize("retries", [0, 1, 2, 4])
def test_retry_date_until_valid(inventory, retries):
    from wkpk1.test.custody import menu_session, check_holder

    output = menu_session(
        [
            "1",
            "1",
            "E1",
            *(["invalid"] * retries),
            "2024-02-29",
            "",
            "",
            "",
            "2",
            inventory["Hardware"],
        ]
    )
    assert output.count("Use the format") == retries
    check_holder(inventory["Hardware"], "E1", "ASSET_ASSIGNED")
