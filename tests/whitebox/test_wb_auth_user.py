"""White-box tests for user creation and password rules (story #20).

Later stories add further tests to this file.
"""
from datetime import datetime, timedelta, timezone

import pytest

from database.user_repository import UserRepository
from services import auth_service as auth
from services.user_service import UserService

U = "services/user_service.py::UserService."
A = "services/auth_service.py::"


@pytest.fixture
def events():
    return []


@pytest.fixture
def svc(tmp_path, events):
    def log(event, actor, **details):
        events.append((event, actor, details))
    service = UserService(UserRepository(tmp_path / "users.json"), audit_logger=log)
    service.create_user("amy", "Amy Pond", "amy@example.com", "Employee", password="Passw0rd1", employee_id="E9")
    events.clear()
    return service


@pytest.mark.parametrize("cid,stored,expected", [
    pytest.param("WB-AUTH-01", None, False, id="WB-AUTH-01"),
    pytest.param("WB-AUTH-02", "md5$1$00$00", False, id="WB-AUTH-02"),
    pytest.param("WB-AUTH-03", "pbkdf2_sha256$x$00$00", False, id="WB-AUTH-03"),
    pytest.param("WB-AUTH-04", "pbkdf2_sha256$1$zz$00", False, id="WB-AUTH-04"),
    pytest.param("WB-AUTH-05", "only-one-part", False, id="WB-AUTH-05"),
])
def test_verify_password_branches(rec, cid, stored, expected):
    got = auth.verify_password("secret", stored)
    rec(A + "verify_password", stored, expected, got)
    assert got is expected


def test_hash_round_trip(rec):
    """WB-AUTH-06: hash format, salt differs, verify true/false."""
    h1, h2 = auth.hash_password("Passw0rd1"), auth.hash_password("Passw0rd1")
    got = (h1.startswith("pbkdf2_sha256$200000$"), h1 != h2, auth.verify_password("Passw0rd1", h1),
           auth.verify_password("nope", h1))
    rec(A + "hash_password / verify_password", "Passw0rd1 twice", (True, True, True, False), got)
    assert got == (True, True, True, False)


@pytest.mark.parametrize("cid,args,message", [
    pytest.param("WB-USR-01", ("", "N", "n@e.com", "Employee"), "required", id="WB-USR-01"),
    pytest.param("WB-USR-02", ("bob", "Bob", "bad", "Employee"), "valid email", id="WB-USR-02"),
    pytest.param("WB-USR-03", ("bob", "Bob", "b@e.com", "Boss"), "valid system role", id="WB-USR-03"),
    pytest.param("WB-USR-04", ("AMY", "Amy 2", "a2@e.com", "Employee"), "username", id="WB-USR-04"),
    pytest.param("WB-USR-05", ("bob", "Bob", "AMY@example.com", "Employee"), "email address", id="WB-USR-05"),
])
def test_create_user_rejections(svc, rec, cid, args, message):
    with pytest.raises(ValueError) as err:
        svc.create_user(*args)
    rec(U + "create_user / _validate", args, f"ValueError({message})", str(err.value))
    assert message in str(err.value)


@pytest.mark.parametrize("cid,password,ok", [
    pytest.param("WB-USR-06", None, False, id="WB-USR-06"),
    pytest.param("WB-USR-07", "Abc1234", False, id="WB-USR-07"),
    pytest.param("WB-USR-08", "abcdefgh", False, id="WB-USR-08"),
    pytest.param("WB-USR-09", "12345678", False, id="WB-USR-09"),
    pytest.param("WB-USR-10", "abcdefg1", True, id="WB-USR-10"),
    pytest.param("WB-USR-20", "abc\x00defg1", False, id="WB-USR-20"),
    pytest.param("WB-USR-21", "abcdefg\uff11", False, id="WB-USR-21"),
])
def test_validate_password(rec, cid, password, ok):
    try:
        UserService.validate_password(password)
        got = True
    except ValueError:
        got = False
    rec(U + "validate_password", password, ok, got)
    assert got is ok


def test_create_without_password(svc, events, rec):
    """WB-USR-11: password=None branch -> no hash; audit called."""
    u = svc.create_user("bob", "Bob", "bob@e.com", "Auditor", performed_by="1")
    rec(U + "create_user", "no password", "hash None, USER_CREATED", (u.password_hash, events[-1][0]))
    assert u.password_hash is None and u.employee_id is None and events[-1][0] == "USER_CREATED"


def test_default_audit_logger_is_noop(tmp_path, rec):
    """WB-USR-19: UserService without an audit logger still works (unit-test friendly)."""
    s = UserService(UserRepository(tmp_path / "u.json"))
    u = s.create_user("zed", "Zed", "z@e.com", "Employee")
    rec(U + "__init__ (_no_audit)", "no audit_logger", "user created", u.username)
    assert u.user_id == 1


@pytest.mark.parametrize("cid,kwargs,expected", [
    pytest.param("WB-USR-13", {}, ["amy", "bob"], id="WB-USR-13"),
    pytest.param("WB-USR-14", {"role": "Auditor"}, ["bob"], id="WB-USR-14"),
    pytest.param("WB-USR-15", {"active": False}, ["bob"], id="WB-USR-15"),
    pytest.param("WB-USR-16", {"search": "pond"}, ["amy"], id="WB-USR-16"),
    pytest.param("WB-USR-17", {"search": "e9"}, ["amy"], id="WB-USR-17"),
])
def test_search_branches(svc, rec, cid, kwargs, expected):
    svc.create_user("bob", "Bob", "bob@e.com", "Auditor")
    svc.deactivate_user(2)
    got = [u.username for u in svc.search_users(**kwargs)]
    rec(U + "search_users", kwargs, expected, got)
    assert got == expected


NOW = datetime(2026, 11, 27, 12, 0, tzinfo=timezone.utc)


@pytest.mark.parametrize("cid,env,expected", [
    pytest.param("WB-AUTH-07", None, 60, id="WB-AUTH-07"),
    pytest.param("WB-AUTH-08", "5", 5, id="WB-AUTH-08"),
    pytest.param("WB-AUTH-09", "0", 1, id="WB-AUTH-09"),
    pytest.param("WB-AUTH-10", "abc", 60, id="WB-AUTH-10"),
])
def test_token_ttl(monkeypatch, rec, cid, env, expected):
    if env is None:
        monkeypatch.delenv("ITAM_TOKEN_TTL_MINUTES", raising=False)
    else:
        monkeypatch.setenv("ITAM_TOKEN_TTL_MINUTES", env)
    got = auth._token_ttl_minutes()
    rec(A + "_token_ttl_minutes", env, expected, got)
    assert got is expected or got == expected


def _token(svc, now=NOW):
    return auth.create_access_token(svc.get_by_username("amy"), now)[0]


def test_decode_valid(svc, rec):
    """WB-AUTH-11: happy path returns the payload."""
    payload = auth.decode_access_token(_token(svc), now=NOW + timedelta(minutes=1))
    rec(A + "decode_access_token", "fresh token", "sub=1, role Employee", payload)
    assert payload["sub"] == 1 and payload["role"] == "Employee" and payload["emp"] == "E9"


@pytest.mark.parametrize("cid,mutate,reason", [
    pytest.param("WB-AUTH-12", lambda t: "", "Malformed", id="WB-AUTH-12"),
    pytest.param("WB-AUTH-13", lambda t: t.replace(".", ".."), "Malformed", id="WB-AUTH-13"),
    pytest.param("WB-AUTH-14", lambda t: t[:-2] + ("AA" if not t.endswith("AA") else "BB"), "Bad signature", id="WB-AUTH-14"),
    pytest.param("WB-AUTH-15", "unreadable", "Unreadable", id="WB-AUTH-15"),
    pytest.param("WB-AUTH-16", "incomplete", "Incomplete", id="WB-AUTH-16"),
    pytest.param("WB-AUTH-17", "expired", "expired", id="WB-AUTH-17"),
])
def test_decode_invalid(svc, rec, cid, mutate, reason):
    import base64, hashlib, hmac
    def signed(body_bytes):
        body = base64.urlsafe_b64encode(body_bytes).rstrip(b"=").decode()
        sig = base64.urlsafe_b64encode(hmac.new(auth._secret_key(), body.encode(), hashlib.sha256).digest()).rstrip(b"=").decode()
        return f"{body}.{sig}"
    if mutate == "unreadable":
        token = signed(b"\xff\xfe not json")
    elif mutate == "incomplete":
        token = signed(b'{"role": "Employee"}')
    elif mutate == "expired":
        token = _token(svc, now=NOW - timedelta(hours=2))
    else:
        token = mutate(_token(svc))
    with pytest.raises(auth.InvalidToken) as err:
        auth.decode_access_token(token, now=NOW)
    rec(A + "decode_access_token", cid, f"InvalidToken({reason})", f"InvalidToken({err.value})")
    assert reason.lower() in str(err.value).lower()


def test_authenticate_success_resets_counters(svc, events, rec):
    """WB-AUTH-18: success path clears failed count and lock, writes LOGIN_SUCCEEDED."""
    user = svc.get_by_username("amy")
    user.failed_login_attempts = 3
    svc.repository.update(user)
    got_user, token, ttl = auth.authenticate(svc, "amy", "Passw0rd1", now=NOW)
    stored = svc.get_by_username("amy")
    rec(A + "authenticate", "correct password after 3 failures", "attempts 0, last_login set, event",
        (stored.failed_login_attempts, stored.last_login_at, events[-1][0]))
    assert stored.failed_login_attempts == 0 and stored.last_login_at == NOW.isoformat()
    assert events[-1][0] == "LOGIN_SUCCEEDED" and token and ttl == 3600


@pytest.mark.parametrize("cid,setup,username,password,exc,event", [
    pytest.param("WB-AUTH-19", None, "ghost", "x", auth.AuthenticationError, "LOGIN_FAILED", id="WB-AUTH-19"),
    pytest.param("WB-AUTH-21", "inactive", "amy", "Passw0rd1", auth.AuthenticationError, "LOGIN_FAILED", id="WB-AUTH-21"),
    pytest.param("WB-AUTH-22", None, "amy", "wrong", auth.AuthenticationError, "LOGIN_FAILED", id="WB-AUTH-22"),
])
def test_authenticate_branches_story25(svc, events, rec, cid, setup, username, password, exc, event):
    user = svc.get_by_username("amy")
    if setup == "inactive":
        user.active = False
        svc.repository.update(user)
    with pytest.raises(exc):
        auth.authenticate(svc, username, password, now=NOW)
    rec(A + "authenticate", f"setup={setup}, user={username}", f"{exc.__name__}, {event}", events[-1][0])
    assert events[-1][0] == event


@pytest.mark.parametrize("cid,case,expected", [
    pytest.param("WB-AUTH-25", "valid", "user dict", id="WB-AUTH-25"),
    pytest.param("WB-AUTH-26", "bad", None, id="WB-AUTH-26"),
    pytest.param("WB-AUTH-27", "inactive", None, id="WB-AUTH-27"),
    pytest.param("WB-AUTH-28", "deleted", None, id="WB-AUTH-28"),
])
def test_resolve_user_from_token(svc, rec, cid, case, expected):
    token = auth.create_access_token(svc.get_by_username("amy"))[0]
    if case == "bad":
        token = "x.y"
    elif case == "inactive":
        svc.deactivate_user(1)
    elif case == "deleted":
        svc.repository.replace_all([])
    got = auth.resolve_user_from_token(svc, token)
    rec(A + "resolve_user_from_token", case, expected, got)
    assert (got is None) == (expected is None)
    if got:
        assert got == {"user_id": "1", "username": "amy", "role": "Employee", "employee_id": "E9"}
