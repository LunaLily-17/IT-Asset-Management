"""White-box tests for user creation and password rules (story #20).

Later stories add further tests to this file.
"""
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
