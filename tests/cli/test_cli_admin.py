"""Terminal tests for the System Administrator stories (#20-#28).

Keyboard input is simulated by the `cli` fixture (see tests/conftest.py).
These tests pass after all SA patches have been applied, because login (#25)
and the later menu actions are added in later patches.
"""
import pytest

from database.user_repository import UserRepository
from services.user_service import UserService
from terminal import app
from tests_support import PASSWORD

ADMIN = ("tino", PASSWORD)
EMPLOYEE = ("franklin", PASSWORD)


def users():
    return UserService(UserRepository())


def test_no_users_tells_you_to_seed(data_dir, monkeypatch, capsys, rec):
    monkeypatch.setattr("builtins.input", lambda prompt="": (_ for _ in ()).throw(EOFError))
    code = app.main()
    out = capsys.readouterr().out
    rec("terminal/app.py::main", "empty data folder", "exit code 1 + seed hint", (code, "database.seed" in out))
    assert code == 1 and "python -m database.seed --reset" in out


def test_end_of_input_exits_cleanly(cli, rec):
    code, out = cli()
    rec("terminal/ui.py::raw", "EOF at login prompt", "Goodbye, exit 0", (code, "Goodbye." in out))
    assert code == 0 and "Goodbye." in out



def test_login_success_logout_exit(cli, rec):
    code, out = cli(*ADMIN, "0", "x")
    rec("terminal/app.py::login, main", "tino / correct password, 0, x", "admin menu, logged out, exit 0",
        (code, "System Administrator - Tino Joseph" in out, "Logged out tino" in out))
    assert code == 0 and "System Administrator - Tino Joseph" in out
    assert "Logged out tino." in out and out.rstrip().endswith("Goodbye.")


def test_login_wrong_password(cli, rec):
    _, out = cli("tino", "wrong-pass")
    rec("terminal/app.py::login -> auth_service.authenticate", "tino / wrong", "Invalid username or password",
        "Invalid username or password" in out)
    assert "Invalid username or password." in out and "Welcome" not in out


def test_login_unknown_user_same_message(cli, rec):
    _, out = cli("nobody", "whatever1")
    rec("terminal/app.py::login", "unknown user", "generic message (no user enumeration)",
        "Invalid username or password" in out)
    assert "Invalid username or password." in out


def test_login_empty_username_reprompts(cli, rec):
    _, out = cli("", *ADMIN)
    rec("terminal/app.py::login", "'' then tino", "asks again, then logs in",
        ("Please enter your username" in out, "Welcome, Tino" in out))
    assert "Please enter your username" in out and "Welcome, Tino Joseph" in out


def test_login_inactive_account_refused(cli, rec):
    users().deactivate_user(4)
    _, out = cli("alex", PASSWORD)
    rec("terminal/app.py::login", "deactivated user alex", "refused", "Welcome" in out)
    assert "Invalid username or password." in out and "Welcome" not in out


def test_invalid_menu_choices(cli, rec):
    _, out = cli(*ADMIN, "99", "abc", "")
    rec("terminal/ui.py::run_menu", "99, abc, empty", "error message each time",
        out.count("Please enter a number from 0 to 5"))
    assert out.count("Please enter a number from 0 to 5, or x to exit.") == 3


def test_b_cancels_an_action(cli, rec):
    _, out = cli(*ADMIN, "1", "4", "newuser", "b")
    rec("terminal/ui.py::ask / run_action", "create user, then b", "Cancelled, nothing saved",
        ("Cancelled." in out, len(users().list_users())))
    assert "Cancelled." in out and len(users().list_users()) == 5


def test_back_and_exit_from_submenu(cli, rec):
    code, out = cli(*ADMIN, "1", "0", "3", "x")
    rec("terminal/ui.py::run_menu", "submenu, 0 back, submenu, x", "back to main menu, then exit",
        (code, "Roles and permissions" in out))
    assert code == 0 and "Roles and permissions\n=====" in out and "Goodbye." in out


def test_required_field_reprompts(cli, rec):
    _, out = cli(*ADMIN, "1", "3", "", "abc", "3")
    rec("terminal/ui.py::ask_int", "'' then 'abc' then 3", "two prompts to retry, then user 3",
        ("required" in out, "whole number" in out, "Franklin Nosike" in out))
    assert "This field is required" in out and "Please enter a whole number." in out
    assert "Franklin Nosike" in out


def test_admin_list_users(cli, rec):
    _, out = cli(*ADMIN, "1", "1")
    rec("terminal/admin.py::list_users -> UserService.list_users", "menu 1,1", "5 seeded users",
        "5 record(s)" in out)
    assert "5 record(s)" in out and all(name in out for name in ("tino", "win", "franklin", "alex", "rohit"))


def test_admin_search_users_by_role(cli, rec):
    _, out = cli(*ADMIN, "1", "2", "", "Employee", "")
    rec("terminal/admin.py::search_users", "role=Employee", "franklin and alex only", "2 record(s)" in out)
    result = out.split("-- Search users (#24) --")[1].split("Status (Enter for any)")[1]
    assert "2 record(s)" in result and "franklin" in result and "alex" in result and "tino" not in result


def test_admin_create_user(cli, rec):
    _, out = cli(*ADMIN, "1", "4", "sam", "Sam Leaver", "sam@example.com", "Employee", "E003",
                 "Secur3pass", "Secur3pass")
    created = users().get_by_username("sam")
    rec("terminal/admin.py::create_user -> UserService.create_user", "sam, Employee, E003",
        "created with id 6", (created and created.user_id, "Created user 6" in out))
    assert "Created user 6 (sam, Employee)." in out and created.employee_id == "E003"


def test_admin_create_user_password_mismatch_then_ok(cli, rec):
    _, out = cli(*ADMIN, "1", "4", "sam", "Sam Leaver", "sam@example.com", "Auditor", "",
                 "Secur3pass", "Different1", "Secur3pass", "Secur3pass")
    rec("terminal/ui.py::ask_secret", "mismatched repeat", "asks again", "do not match" in out)
    assert "The passwords do not match" in out and "Created user 6" in out


@pytest.mark.parametrize("email, password, expected", [
    ("not-an-email", "Secur3pass", "email: value is not a valid email address"),
    ("sam@example.com", "lettersonly", "letter and one number"),
    ("franklin@example.com", "Secur3pass", "email address is already in use"),
], ids=["bad-email", "weak-password", "duplicate-email"])
def test_admin_create_user_rejected(cli, rec, email, password, expected):
    _, out = cli(*ADMIN, "1", "4", "sam", "Sam Leaver", email, "Auditor", "", password, password)
    rec("terminal/admin.py::create_user", f"email={email}, password={password}", expected,
        out.split("Error: ")[-1].splitlines()[0] if "Error: " in out else "no error")
    assert "Error:" in out and expected in out and users().get_by_username("sam") is None


def test_admin_edit_user_keeps_defaults(cli, rec):
    _, out = cli(*ADMIN, "1", "5", "3", "", "Franklin N. Nosike", "", "")
    user = users().get_user(3)
    rec("terminal/admin.py::edit_user -> UserService.update_user", "change full name only",
        "name changed, rest kept", (user.full_name, user.email, user.role))
    assert user.full_name == "Franklin N. Nosike" and user.email == "franklin@example.com"
    assert user.role == "Employee"


def test_admin_edit_user_duplicate_email(cli, rec):
    _, out = cli(*ADMIN, "1", "5", "4", "", "", "franklin@example.com", "")
    rec("terminal/admin.py::edit_user", "alex -> franklin's email", "Error: already in use",
        "already in use" in out)
    assert "Error: That email address is already in use." in out


def test_admin_cannot_deactivate_self(cli, rec):
    _, out = cli(*ADMIN, "1", "6", "1")
    rec("terminal/admin.py::deactivate_user", "own id 1", "refused", "cannot deactivate your own" in out)
    assert "Error: You cannot deactivate your own account." in out and users().get_user(1).active


def test_admin_deactivate_user(cli, rec):
    _, out = cli(*ADMIN, "1", "6", "4", "y")
    rec("terminal/admin.py::deactivate_user -> UserService.deactivate_user", "user 4, confirm y",
        "alex inactive", users().get_user(4).active)
    assert "alex is now inactive" in out and users().get_user(4).active is False


def test_admin_deactivate_needs_confirmation(cli, rec):
    _, out = cli(*ADMIN, "1", "6", "4", "")
    rec("terminal/admin.py::deactivate_user", "user 4, Enter (default No)", "cancelled", users().get_user(4).active)
    assert "Cancelled." in out and users().get_user(4).active is True


def test_admin_assign_role(cli, rec):
    _, out = cli(*ADMIN, "1", "7", "5", "Asset Manager")
    rec("terminal/admin.py::assign_role -> UserService.assign_role", "user 5 -> Asset Manager",
        "role changed", users().get_user(5).role)
    assert "rohit is now a Asset Manager." in out and users().get_user(5).role == "Asset Manager"


def test_admin_view_unknown_user(cli, rec):
    _, out = cli(*ADMIN, "1", "3", "42")
    rec("terminal/admin.py::_pick_user", "id 42", "Error: no user", "No user account has ID 42" in out)
    assert "Error: No user account has ID 42." in out


def test_admin_reset_password_then_login(cli, rec):
    _, out = cli(*ADMIN, "1", "8", "3", "NewPassw0rd", "NewPassw0rd", "0", "0", "franklin", "NewPassw0rd")
    rec("terminal/admin.py::reset_password -> UserService.set_password", "franklin -> NewPassw0rd",
        "franklin can log in with it", "Welcome, Franklin" in out)
    assert "Password updated for franklin." in out and "Welcome, Franklin Nosike" in out


def test_admin_roles_and_permissions(cli, rec):
    _, out = cli(*ADMIN, "3", "1", "2", "Auditor", "audit:read, audit:report")
    rec("terminal/admin.py::update_permissions", "Auditor -> audit:read, audit:report",
        "permissions replaced", "Auditor now has: audit:read, audit:report" in out)
    assert "asset:create" in out and "Auditor now has: audit:read, audit:report" in out


def test_admin_categories(cli, rec):
    _, out = cli(*ADMIN, "4", "2", "Docking Station", "DOCK", "", "2", "Bad", "BAD CODE!", "", "1", "4")
    rec("terminal/admin.py::add_category", "DOCK ok, then 'BAD CODE!'", "first added, second rejected",
        ("Added category" in out, "should match pattern" in out))
    assert "Added category 5: Docking Station (DOCK)." in out
    assert "Error: code: String should match pattern" in out
    assert "Available" in out.split("-- List asset statuses --")[1]


def test_admin_update_category(cli, rec):
    _, out = cli(*ADMIN, "4", "3", "1", "", "Laptops and notebooks", "Inactive")
    rec("terminal/admin.py::update_category", "category 1 description + Inactive", "saved, inactive",
        "active: False" in out)
    assert "Saved category 1: Laptop (active: False)." in out
