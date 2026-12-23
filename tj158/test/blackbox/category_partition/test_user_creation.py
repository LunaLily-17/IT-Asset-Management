"""CP01–CP12: valid and invalid equivalence classes for creating accounts."""
import pytest

ROLES = ["Asset Manager", "Employee", "Auditor", "System Administrator"]


@pytest.mark.parametrize("role", ROLES)
def test_cp01_create_each_role(users, role):
    user = users.create_user("newuser", "New User", "new@example.com", role, password="Secur3pass")
    assert user.role == role and user.active and user.user_id == 6


@pytest.mark.parametrize("field", ["username", "full_name", "email", "role"])
@pytest.mark.parametrize("blank", ["", "   ", None])
def test_cp02_missing_required_fields(users, field, blank):
    data = dict(username="newuser", full_name="New User", email="new@example.com", role="Employee")
    data[field] = blank
    with pytest.raises(ValueError, match="required"):
        users.create_user(**data)
    assert len(users.list_users()) == 5


@pytest.mark.parametrize("email", ["not-an-email", "a@b", "a b@example.com", "@example.com"])
def test_cp03_invalid_email(users, email):
    with pytest.raises(ValueError, match="valid email"):
        users.create_user("newuser", "New User", email, "Employee")


@pytest.mark.parametrize("role", ["Manager", "admin", "employee"])
def test_cp04_unknown_role(users, role):
    with pytest.raises(ValueError, match="valid system role"):
        users.create_user("newuser", "New User", "new@example.com", role)


def test_cp05_duplicate_username_ignores_case(users):
    with pytest.raises(ValueError, match="username is already in use"):
        users.create_user(" FRANKLIN ", "Other", "other@example.com", "Employee")


def test_cp06_duplicate_email_ignores_case(users):
    with pytest.raises(ValueError, match="email address is already in use"):
        users.create_user("other", "Other", "ALEX@EXAMPLE.COM", "Employee")


def test_cp07_values_are_trimmed(users):
    user = users.create_user("  sam ", " Sam Leaver ", " sam@example.com ", " Auditor ")
    assert (user.username, user.full_name, user.email, user.role) == (
        "sam", "Sam Leaver", "sam@example.com", "Auditor")


def test_cp08_employee_id_is_optional(users):
    assert users.create_user("sam", "Sam", "sam@example.com", "Auditor").employee_id is None
    assert users.create_user("kim", "Kim", "kim@example.com", "Employee", employee_id=" E9 ").employee_id == "E9"
