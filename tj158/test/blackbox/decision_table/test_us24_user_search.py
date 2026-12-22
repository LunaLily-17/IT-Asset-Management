"""#24 Decision table for search text, role and status filters combined."""
import pytest

from tj158.test.conftest import PASSWORD  # noqa: F401

RULES = [
    # search, role, active, expected usernames
    (None, None, None, ["alex", "franklin", "rohit", "tino", "win"]),
    ("example.com", "Employee", None, ["alex", "franklin"]),
    (None, "Employee", False, ["alex"]),
    (None, None, False, ["alex", "win"]),
    ("a", "Auditor", True, ["rohit"]),
    ("franklin", "Auditor", None, []),
    ("MORGAN", "Employee", True, []),
    ("nosike", None, True, ["franklin"]),
]


@pytest.mark.parametrize("search,role,active,expected", RULES)
def test_filter_combinations(users, search, role, active, expected):
    users.deactivate_user(2)
    users.deactivate_user(4)
    found = users.search_users(search=search, role=role, active=active)
    assert sorted(u.username for u in found) == expected
    assert [u.user_id for u in found] == sorted(u.user_id for u in found)


def test_search_results_never_expose_password_hash_in_menu(cli):
    _, output = cli("1", "1", "0", "0")
    assert "pbkdf2" not in output
