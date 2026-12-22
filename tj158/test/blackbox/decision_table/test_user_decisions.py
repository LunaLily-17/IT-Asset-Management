"""DT01–DT07: decision rules for duplicate accounts, login and lockout."""
import pytest

from services import auth_service as auth
from tj158.test.conftest import PASSWORD


@pytest.mark.parametrize("username,email,message", [
    ("alex", "new@example.com", "username is already in use"),
    ("new", "alex@example.com", "email address is already in use"),
    ("ALEX", "ALEX@example.com", "username is already in use"),
])
def test_dt01_duplicate_rules(users, username, email, message):
    with pytest.raises(ValueError, match=message):
        users.create_user(username, "New User", email, "Employee")
    assert len(users.list_users()) == 5


def test_dt02_edit_may_keep_own_username_and_email(users):
    changed = users.update_user(4, "alex", "Alex Morgan", "alex@example.com", "Auditor")
    assert changed.role == "Auditor"


def test_dt03_edit_cannot_take_another_email(users):
    with pytest.raises(ValueError, match="email address is already in use"):
        users.update_user(4, "alex", "Alex Morgan", "win@example.com", "Employee")


@pytest.mark.parametrize("active,password,ok", [
    (True, PASSWORD, True), (True, "Wrong1234", False), (False, PASSWORD, False), (False, "Wrong1234", False),
])
def test_dt04_login_needs_active_account_and_right_password(users, active, password, ok):
    if not active:
        users.deactivate_user(4)
    if ok:
        assert auth.authenticate(users, "alex", password)[0].username == "alex"
    else:
        with pytest.raises(auth.AuthenticationError, match=auth.GENERIC_LOGIN_ERROR):
            auth.authenticate(users, "alex", password)


def test_dt05_locked_account_rejected_even_with_right_password(users):
    for _ in range(5):
        with pytest.raises(auth.AuthenticationError):
            auth.authenticate(users, "alex", "Wrong1234")
    with pytest.raises(auth.AccountLocked):
        auth.authenticate(users, "alex", PASSWORD)


def test_dt06_success_after_failures_resets_counter(users):
    for _ in range(3):
        with pytest.raises(auth.AuthenticationError):
            auth.authenticate(users, "alex", "Wrong1234")
    auth.authenticate(users, "alex", PASSWORD)
    assert users.get_by_username("alex").failed_login_attempts == 0


def test_dt07_role_assignment_rules(users):
    users.deactivate_user(5)
    with pytest.raises(ValueError, match="inactive"):
        users.assign_role(5, "Auditor")
    with pytest.raises(LookupError):
        users.assign_role(50, "Auditor")
