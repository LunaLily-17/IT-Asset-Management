"""#24 black-box input groups, decisions and boundary values for user search."""
import copy

import pytest

from database import db_json


def test_bb01_list_all_users_sorted(users):
    assert [u.user_id for u in users.search_users()] == [1, 2, 3, 4, 5]


@pytest.mark.parametrize("text,expected", [
    ("tino", ["tino"]), ("KYI", ["win"]), ("morgan", ["alex"]), ("rohit@example.com", ["rohit"]),
    ("E001", ["franklin"]), ("example.com", ["alex", "franklin", "rohit", "tino", "win"]),
])
def test_bb02_text_matches(users, text, expected):
    assert sorted(u.username for u in users.search_users(search=text)) == expected


@pytest.mark.parametrize("role", ["Asset Manager", "Auditor", "System Administrator"])
def test_bb03_role_filter(users, role):
    found = users.search_users(role=role)
    assert found and all(u.role == role for u in found)


def test_bb04_unknown_role_filter_is_empty(users):
    assert users.search_users(role="Guest") == []


def test_bb05_active_filter(users):
    users.deactivate_user(3)
    assert [u.username for u in users.search_users(active=False)] == ["franklin"]
    assert "franklin" not in [u.username for u in users.search_users(active=True)]


def test_bb06_combined_filters(users):
    users.deactivate_user(4)
    assert [u.username for u in users.search_users(search="a", role="Employee", active=True)] == ["franklin"]


def test_bb07_no_match(users):
    assert users.search_users(search="no such person") == []


def test_bb08_whitespace_search_returns_all(users):
    assert len(users.search_users(search="   ")) == 5


def test_bb09_view_single_user(users):
    assert users.get_user(5).username == "rohit"
    assert users.get_user(6) is None


def test_bb10_search_does_not_change_storage(users, seeded):
    before_users = (seeded / "users.json").read_bytes()
    before_db = copy.deepcopy(db_json.DB)
    users.search_users(search="alex", role="Employee")
    users.get_user(1)
    assert (seeded / "users.json").read_bytes() == before_users
    assert db_json.DB == before_db


def test_bb11_public_dict_hides_password_hash(users):
    public = users.get_user(1).to_public_dict()
    assert "password_hash" not in public
    assert public["username"] == "tino"


def test_bb12_menu_search_by_status(cli):
    _, output = cli("1", "6", "4", "y", "0", "1", "2", "", "", "Inactive", "0", "0")
    section = output.split("-- Search users --")[1]
    assert "alex" in section
    assert "franklin" not in section


def test_bb13_menu_view_user(cli):
    _, output = cli("1", "3", "2", "0", "0")
    assert "Kyi Phyu Win" in output
    assert "pbkdf2" not in output
