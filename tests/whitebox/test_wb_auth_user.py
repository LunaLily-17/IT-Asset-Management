"""Unit tests for user management, password validation, and token authentication."""

import base64
import hashlib
import hmac
from datetime import datetime, timedelta, timezone

import pytest

from database.user_repository import UserRepository
from services import auth_service as auth
from services.user_service import UserService

USER_SERVICE_TARGET = "services/user_service.py::UserService."
AUTH_SERVICE_TARGET = "services/auth_service.py::"
FIXED_NOW = datetime(2026, 11, 27, 12, 0, tzinfo=timezone.utc)


@pytest.fixture
def audit_events():
    return []


@pytest.fixture
def user_service(tmp_path, audit_events):
    def record_event(event, actor, **details):
        audit_events.append((event, actor, details))

    service = UserService(UserRepository(tmp_path / "users.json"), audit_logger=record_event)
    service.create_user(
        "amy",
        "Amy Pond",
        "amy@example.com",
        "Employee",
        password="Passw0rd1",
        employee_id="E9",
    )
    audit_events.clear()
    return service


def _make_token(user_service, now=FIXED_NOW):
    return auth.create_access_token(user_service.get_by_username("amy"), now)[0]


def _sign_raw_body(body_bytes: bytes) -> str:
    body = base64.urlsafe_b64encode(body_bytes).rstrip(b"=").decode("ascii")
    digest = hmac.new(auth._secret_key(), body.encode("ascii"), hashlib.sha256).digest()
    signature = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return f"{body}.{signature}"


@pytest.mark.parametrize(
    ("stored_hash", "expected"),
    [
        (None, False),
        ("md5$1$00$00", False),
        ("pbkdf2_sha256$x$00$00", False),
        ("pbkdf2_sha256$1$zz$00", False),
        ("only-one-part", False),
    ],
    ids=["missing", "wrong-algo", "bad-iterations", "bad-salt-hex", "malformed"],
)
def test_verify_password_rejects_invalid_hashes(rec, stored_hash, expected):
    result = auth.verify_password("secret", stored_hash)
    rec(AUTH_SERVICE_TARGET + "verify_password", stored_hash, expected, result)
    assert result is expected


def test_password_hashing_uses_random_salt_and_verifies(rec):
    first_hash = auth.hash_password("Passw0rd1")
    second_hash = auth.hash_password("Passw0rd1")
    checks = (
        first_hash.startswith("pbkdf2_sha256$200000$"),
        first_hash != second_hash,
        auth.verify_password("Passw0rd1", first_hash),
        auth.verify_password("nope", first_hash),
    )
    rec(
        AUTH_SERVICE_TARGET + "hash_password / verify_password",
        "Passw0rd1 twice",
        (True, True, True, False),
        checks,
    )
    assert checks == (True, True, True, False)


@pytest.mark.parametrize(
    ("args", "expected_fragment"),
    [
        (("", "N", "n@e.com", "Employee"), "required"),
        (("bob", "Bob", "bad", "Employee"), "valid email"),
        (("bob", "Bob", "b@e.com", "Boss"), "valid system role"),
        (("AMY", "Amy 2", "a2@e.com", "Employee"), "username"),
        (("bob", "Bob", "AMY@example.com", "Employee"), "email address"),
    ],
    ids=["missing-field", "bad-email", "bad-role", "duplicate-username", "duplicate-email"],
)
def test_create_user_rejects_invalid_or_duplicate_data(user_service, rec, args, expected_fragment):
    with pytest.raises(ValueError) as exc_info:
        user_service.create_user(*args)
    rec(
        USER_SERVICE_TARGET + "create_user / _validate",
        args,
        f"ValueError({expected_fragment})",
        str(exc_info.value),
    )
    assert expected_fragment in str(exc_info.value)


@pytest.mark.parametrize(
    ("password", "is_valid"),
    [
        (None, False),
        ("Abc1234", False),
        ("abcdefgh", False),
        ("12345678", False),
        ("abcdefg1", True),
        ("abc\x00defg1", False),
        ("abcdefg\uff11", False),
    ],
    ids=[
        "none",
        "too-short",
        "no-digit",
        "no-letter",
        "valid",
        "control-char",
        "fullwidth-digit",
    ],
)
def test_validate_password_rules(rec, password, is_valid):
    try:
        UserService.validate_password(password)
        actual = True
    except ValueError:
        actual = False
    rec(USER_SERVICE_TARGET + "validate_password", password, is_valid, actual)
    assert actual is is_valid


def test_create_user_without_password_leaves_hash_empty(user_service, audit_events, rec):
    created = user_service.create_user("bob", "Bob", "bob@e.com", "Auditor", performed_by="1")
    rec(
        USER_SERVICE_TARGET + "create_user",
        "no password",
        "hash None, USER_CREATED",
        (created.password_hash, audit_events[-1][0]),
    )
    assert created.password_hash is None
    assert created.employee_id is None
    assert audit_events[-1][0] == "USER_CREATED"


def test_user_service_works_without_audit_logger(tmp_path, rec):
    service = UserService(UserRepository(tmp_path / "u.json"))
    created = service.create_user("zed", "Zed", "z@e.com", "Employee")
    rec(USER_SERVICE_TARGET + "__init__ (_no_audit)", "no audit_logger", "user created", created.username)
    assert created.user_id == 1


@pytest.mark.parametrize(
    ("filters", "expected_usernames"),
    [
        ({}, ["amy", "bob"]),
        ({"role": "Auditor"}, ["bob"]),
        ({"active": False}, ["bob"]),
        ({"search": "pond"}, ["amy"]),
        ({"search": "e9"}, ["amy"]),
    ],
    ids=["all", "by-role", "inactive-only", "by-name", "by-employee-id"],
)
def test_search_users_filters(user_service, rec, filters, expected_usernames):
    user_service.create_user("bob", "Bob", "bob@e.com", "Auditor")
    user_service.deactivate_user(2)
    matched = [u.username for u in user_service.search_users(**filters)]
    rec(USER_SERVICE_TARGET + "search_users", filters, expected_usernames, matched)
    assert matched == expected_usernames


@pytest.mark.parametrize(
    ("env_value", "expected_minutes"),
    [
        (None, 60),
        ("5", 5),
        ("0", 1),
        ("abc", 60),
    ],
    ids=["unset", "valid", "clamped-to-min", "non-numeric"],
)
def test_token_ttl_from_env(monkeypatch, rec, env_value, expected_minutes):
    if env_value is None:
        monkeypatch.delenv("ITAM_TOKEN_TTL_MINUTES", raising=False)
    else:
        monkeypatch.setenv("ITAM_TOKEN_TTL_MINUTES", env_value)
    actual = auth._token_ttl_minutes()
    rec(AUTH_SERVICE_TARGET + "_token_ttl_minutes", env_value, expected_minutes, actual)
    assert actual == expected_minutes


def test_decode_valid_access_token(user_service, rec):
    token = _make_token(user_service)
    payload = auth.decode_access_token(token, now=FIXED_NOW + timedelta(minutes=1))
    rec(AUTH_SERVICE_TARGET + "decode_access_token", "fresh token", "sub=1, role Employee", payload)
    assert payload["sub"] == 1
    assert payload["role"] == "Employee"
    assert payload["emp"] == "E9"


@pytest.mark.parametrize(
    ("case", "reason_fragment"),
    [
        ("empty", "Malformed"),
        ("double-dot", "Malformed"),
        ("bad-sig", "Bad signature"),
        ("unreadable", "Unreadable"),
        ("incomplete", "Incomplete"),
        ("expired", "expired"),
    ],
)
def test_decode_invalid_access_token(user_service, rec, case, reason_fragment):
    base_token = _make_token(user_service)
    if case == "empty":
        token = ""
    elif case == "double-dot":
        token = base_token.replace(".", "..")
    elif case == "bad-sig":
        suffix = "AA" if not base_token.endswith("AA") else "BB"
        token = base_token[:-2] + suffix
    elif case == "unreadable":
        token = _sign_raw_body(b"\xff\xfe not json")
    elif case == "incomplete":
        token = _sign_raw_body(b'{"role": "Employee"}')
    elif case == "expired":
        token = _make_token(user_service, now=FIXED_NOW - timedelta(hours=2))

    with pytest.raises(auth.InvalidToken) as exc_info:
        auth.decode_access_token(token, now=FIXED_NOW)
    rec(
        AUTH_SERVICE_TARGET + "decode_access_token",
        case,
        f"InvalidToken({reason_fragment})",
        f"InvalidToken({exc_info.value})",
    )
    assert reason_fragment.lower() in str(exc_info.value).lower()


def test_authenticate_success_clears_failures_and_audits(user_service, audit_events, rec):
    amy = user_service.get_by_username("amy")
    amy.failed_login_attempts = 3
    user_service.repository.update(amy)

    _, token, ttl = auth.authenticate(user_service, "amy", "Passw0rd1", now=FIXED_NOW)
    updated = user_service.get_by_username("amy")
    rec(
        AUTH_SERVICE_TARGET + "authenticate",
        "valid password after 3 failures",
        "attempts 0, last_login set, event",
        (updated.failed_login_attempts, updated.last_login_at, audit_events[-1][0]),
    )
    assert updated.failed_login_attempts == 0
    assert updated.last_login_at == FIXED_NOW.isoformat()
    assert audit_events[-1][0] == "LOGIN_SUCCEEDED"
    assert token
    assert ttl == 3600


@pytest.mark.parametrize(
    ("account_state", "username", "password", "expected_exc", "expected_event"),
    [
        (None, "ghost", "x", auth.AuthenticationError, "LOGIN_FAILED"),
        ("inactive", "amy", "Passw0rd1", auth.AuthenticationError, "LOGIN_FAILED"),
        (None, "amy", "wrong", auth.AuthenticationError, "LOGIN_FAILED"),
    ],
    ids=["unknown-user", "inactive-user", "wrong-password"],
)
def test_authenticate_failed_login_cases(
    user_service,
    audit_events,
    rec,
    account_state,
    username,
    password,
    expected_exc,
    expected_event,
):
    amy = user_service.get_by_username("amy")
    if account_state == "inactive":
        amy.active = False
        user_service.repository.update(amy)

    with pytest.raises(expected_exc):
        auth.authenticate(user_service, username, password, now=FIXED_NOW)
    rec(
        AUTH_SERVICE_TARGET + "authenticate",
        f"state={account_state}, user={username}",
        f"{expected_exc.__name__}, {expected_event}",
        audit_events[-1][0],
    )
    assert audit_events[-1][0] == expected_event


@pytest.mark.parametrize(
    ("lock_state", "password", "expected_exc", "expected_event"),
    [
        ("active-lock", "Passw0rd1", auth.AccountLocked, "LOGIN_BLOCKED"),
        ("at-threshold", "wrong", auth.AccountLocked, "ACCOUNT_LOCKED"),
        ("expired-lock", "Passw0rd1", None, "LOGIN_SUCCEEDED"),
    ],
)
def test_authenticate_lockout_transitions(
    user_service,
    audit_events,
    rec,
    lock_state,
    password,
    expected_exc,
    expected_event,
):
    amy = user_service.get_by_username("amy")
    if lock_state == "active-lock":
        amy.locked_until = (FIXED_NOW + timedelta(minutes=5)).isoformat()
    elif lock_state == "expired-lock":
        amy.locked_until = (FIXED_NOW - timedelta(minutes=1)).isoformat()
    elif lock_state == "at-threshold":
        amy.failed_login_attempts = 4
    user_service.repository.update(amy)

    if expected_exc:
        with pytest.raises(expected_exc):
            auth.authenticate(user_service, "amy", password, now=FIXED_NOW)
    else:
        auth.authenticate(user_service, "amy", password, now=FIXED_NOW)

    rec(
        AUTH_SERVICE_TARGET + "authenticate",
        f"lock_state={lock_state}",
        f"{expected_exc.__name__ if expected_exc else 'ok'}, {expected_event}",
        audit_events[-1][0],
    )
    assert audit_events[-1][0] == expected_event
    if lock_state == "at-threshold":
        stored = user_service.get_by_username("amy")
        assert stored.locked_until == (FIXED_NOW + timedelta(minutes=auth.LOCKOUT_MINUTES)).isoformat()


@pytest.mark.parametrize(
    ("token_case", "expect_user"),
    [
        ("valid", True),
        ("malformed", False),
        ("inactive", False),
        ("deleted", False),
    ],
)
def test_resolve_user_from_token(user_service, rec, token_case, expect_user):
    token = auth.create_access_token(user_service.get_by_username("amy"))[0]
    if token_case == "malformed":
        token = "x.y"
    elif token_case == "inactive":
        user_service.deactivate_user(1)
    elif token_case == "deleted":
        user_service.repository.replace_all([])

    resolved = auth.resolve_user_from_token(user_service, token)
    rec(AUTH_SERVICE_TARGET + "resolve_user_from_token", token_case, expect_user, resolved)
    assert (resolved is not None) is expect_user
    if resolved:
        assert resolved == {
            "user_id": "1",
            "username": "amy",
            "role": "Employee",
            "employee_id": "E9",
        }


def test_update_role_and_lookup_errors(user_service, rec):
    user_service.create_user("bob", "Bob", "bob@e.com", "Auditor")
    error_types = []
    failing_calls = [
        lambda: user_service.update_user(99, "x", "X", "x@e.com", "Employee"),
        lambda: user_service.update_user(1, "bob", "Amy", "amy@example.com", "Employee"),
        lambda: user_service.assign_role(1, "Boss"),
        lambda: user_service.set_password(99, "abcdefg1"),
        lambda: user_service.unlock_user(99),
    ]
    for call in failing_calls:
        try:
            call()
            error_types.append("ok")
        except (LookupError, ValueError) as exc:
            error_types.append(type(exc).__name__)

    user_service.deactivate_user(2)
    try:
        user_service.assign_role(2, "Employee")
    except ValueError:
        error_types.append("ValueError")

    expected_types = ["LookupError", "ValueError", "ValueError", "LookupError", "LookupError", "ValueError"]
    rec(
        USER_SERVICE_TARGET + "update_user / assign_role / set_password / unlock_user / _require",
        "error paths",
        expected_types,
        error_types,
    )
    assert error_types == expected_types
    assert user_service.repository.get_by_id("abc") is None
    with pytest.raises(LookupError):
        user_service.deactivate_user(42)


def test_password_reset_unlock_and_locked_query(user_service, audit_events, rec):
    amy = user_service.get_by_username("amy")
    amy.locked_until = (FIXED_NOW + timedelta(minutes=10)).isoformat()
    user_service.repository.update(amy)

    locked_names = [u.username for u in user_service.list_locked_users(FIXED_NOW.isoformat())]
    user_service.set_password(1, "N3wPassword")
    after_reset = user_service.get_by_username("amy")
    user_service.unlock_user(1)

    rec(
        USER_SERVICE_TARGET + "set_password / list_locked_users / unlock_user",
        "locked amy",
        "listed, then lock cleared",
        (locked_names, after_reset.locked_until, [e[0] for e in audit_events]),
    )
    assert locked_names == ["amy"]
    assert after_reset.locked_until is None
    assert auth.verify_password("N3wPassword", after_reset.password_hash)
    assert [e[0] for e in audit_events] == ["USER_PASSWORD_SET", "USER_UNLOCKED"]


def test_failed_login_counter_resets_after_success(user_service, rec):
    for _ in range(4):
        with pytest.raises(auth.AuthenticationError):
            auth.authenticate(user_service, "amy", "wrong-pass", now=FIXED_NOW)

    auth.authenticate(user_service, "amy", "Passw0rd1", now=FIXED_NOW)

    for _ in range(4):
        with pytest.raises(auth.AuthenticationError):
            auth.authenticate(user_service, "amy", "wrong-pass", now=FIXED_NOW)

    after = user_service.get_by_username("amy")
    state = (after.failed_login_attempts, after.locked_until)
    rec(AUTH_SERVICE_TARGET + "authenticate (failed attempt counter)", "4 wrong, correct, 4 wrong", "(4, None)", state)
    assert state == (4, None)


def test_unlock_restores_login_access(user_service, audit_events, rec):
    amy = user_service.get_by_username("amy")
    amy.locked_until = (FIXED_NOW + timedelta(minutes=10)).isoformat()
    user_service.repository.update(amy)

    with pytest.raises(auth.AccountLocked):
        auth.authenticate(user_service, "amy", "Passw0rd1", now=FIXED_NOW)

    user_service.unlock_user(1, performed_by="admin")
    logged_in_user, _, _ = auth.authenticate(user_service, "amy", "Passw0rd1", now=FIXED_NOW)

    rec(
        USER_SERVICE_TARGET + "unlock_user -> authenticate",
        "locked amy, admin unlocks, valid password",
        "login succeeds",
        logged_in_user.username,
    )
    assert logged_in_user.username == "amy"
    assert audit_events[-1][0] == "LOGIN_SUCCEEDED"
    assert ("USER_UNLOCKED", "admin") == audit_events[-2][:2]