"""BV01–BV09: boundaries on usernames, passwords, IDs and lockout attempts."""
import pytest
from pydantic import ValidationError

from database.user_repository import UserRepository
from models.system_admin_schema import PasswordReset, UserCreate
from services import auth_service as auth
from services.user_service import UserService

VALID = dict(username="sam", full_name="Sam Leaver", email="sam@example.com",
             role="Employee", password="Secur3pass")


@pytest.mark.parametrize("size", [0, 1, 2])
def test_bv01_username_below_minimum(size):
    with pytest.raises(ValidationError):
        UserCreate(**dict(VALID, username="u" * size))


@pytest.mark.parametrize("size", [3, 50])
def test_bv02_username_at_limits(size):
    assert UserCreate(**dict(VALID, username="u" * size)).username == "u" * size


def test_bv03_username_above_maximum():
    with pytest.raises(ValidationError):
        UserCreate(**dict(VALID, username="u" * 51))


@pytest.mark.parametrize("size,valid", [(7, False), (8, True), (9, True), (128, True), (129, False)])
def test_bv04_password_length_limits(size, valid):
    password = "a1" * 65
    password = password[:size]
    if valid:
        assert len(PasswordReset(password=password).password) == size
    else:
        with pytest.raises(ValidationError):
            PasswordReset(password=password)


@pytest.mark.parametrize("password,valid", [("abcdefg1", True), ("abcdefg", False),
                                            ("12345678", False), ("a1234567", True)])
def test_bv05_password_letter_and_digit(seeded, password, valid):
    service = UserService(UserRepository())
    if valid:
        service.validate_password(password)
    else:
        with pytest.raises(ValueError):
            service.validate_password(password)


@pytest.mark.parametrize("user_id", ["abc", None, ""])
def test_bv06_non_numeric_ids_find_nothing(users, user_id):
    assert users.get_user(user_id) is None


def test_bv07_ids_as_strings_and_beyond_range(users):
    assert users.get_user("1").username == "tino"
    assert users.get_user(0) is None
    assert users.get_user(6) is None
    assert users.get_user(-1) is None


@pytest.mark.parametrize("failures", [3, 4])
def test_bv08_attempts_below_lockout(users, failures):
    for _ in range(failures):
        with pytest.raises(auth.AuthenticationError) as caught:
            auth.authenticate(users, "alex", "Wrong1234")
        assert not isinstance(caught.value, auth.AccountLocked)
    assert users.get_by_username("alex").failed_login_attempts == failures


def test_bv09_fifth_failure_locks_account(users):
    for _ in range(4):
        with pytest.raises(auth.AuthenticationError):
            auth.authenticate(users, "alex", "Wrong1234")
    with pytest.raises(auth.AccountLocked):
        auth.authenticate(users, "alex", "Wrong1234")
    assert users.get_by_username("alex").locked_until is not None
