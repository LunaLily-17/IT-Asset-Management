"""Statement and branch coverage of UserService.search_users and lookups."""
import pytest


@pytest.mark.parametrize("filters,expected", [
    ({}, 5),
    ({"role": "Employee"}, 2),
    ({"active": True}, 5),
    ({"search": "alex"}, 1),
    ({"search": "E00"}, 2),
    ({"search": "alex", "role": "Auditor"}, 0),
    ({"role": "Employee", "active": False}, 0),
])
def test_search_paths(users, filters, expected):
    assert len(users.search_users(**filters)) == expected


def test_employee_id_none_is_safe(users):
    users.create_user("noid", "No Id", "noid@example.com", "Auditor")
    assert [u.username for u in users.search_users(search="noid")] == ["noid"]


def test_results_sorted_by_id(users):
    found = users.search_users(search="a")
    assert [u.user_id for u in found] == sorted(u.user_id for u in found)


def test_lookup_helpers(users):
    assert users.get_by_username("TINO").user_id == 1
    assert users.list_users()[0].username == "tino"
