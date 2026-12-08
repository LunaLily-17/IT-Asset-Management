"""Terminal integration tests covering System Administrator user stories (#20-#28).

Input is driven via the `cli` fixture in `tests/conftest.py`. Because login (#25)
and several admin menu flows land across later patches, these tests expect the
full set of System Administrator patches to be in place.
"""

import pytest

from database.user_repository import UserRepository
from services.user_service import UserService
from terminal import app
from tests_support import PASSWORD

ADMIN_CREDS = ("tino", PASSWORD)
EMPLOYEE_CREDS = ("franklin", PASSWORD)


def user_service() -> UserService:
    return UserService(UserRepository())


def test_empty_db_prompts_to_seed(data_dir, monkeypatch, capsys, rec):
    def raise_eof(_prompt=""):
        raise EOFError

    monkeypatch.setattr("builtins.input", raise_eof)
    exit_code = app.main()
    output = capsys.readouterr().out
    rec(
        "terminal/app.py::main",
        "empty data folder",
        "exit code 1 + seed hint",
        (exit_code, "database.seed" in output),
    )
    assert exit_code == 1
    assert "python -m database.seed --reset" in output


def test_eof_at_login_exits_cleanly(cli, rec):
    exit_code, output = cli()
    rec("terminal/ui.py::raw", "EOF at login prompt", "Goodbye, exit 0", (exit_code, "Goodbye." in output))
    assert exit_code == 0
    assert "Goodbye." in output


def test_login_logout_and_exit(cli, rec):
    exit_code, output = cli(*ADMIN_CREDS, "0", "x")
    rec(
        "terminal/app.py::login, main",
        "tino / correct password, 0, x",
        "admin menu, logged out, exit 0",
        (exit_code, "System Administrator - Tino Joseph" in output, "Logged out tino" in output),
    )
    assert exit_code == 0
    assert "System Administrator - Tino Joseph" in output
    assert "Logged out tino." in output
    assert output.rstrip().endswith("Goodbye.")


def test_wrong_password_rejected(cli, rec):
    _, output = cli("tino", "wrong-pass")
    rec(
        "terminal/app.py::login -> auth_service.authenticate",
        "tino / wrong",
        "Invalid username or password",
        "Invalid username or password" in output,
    )
    assert "Invalid username or password." in output
    assert "Welcome" not in output


def test_unknown_user_gives_generic_error(cli, rec):
    _, output = cli("nobody", "whatever1")
    rec(
        "terminal/app.py::login",
        "unknown user",
        "generic message (no user enumeration)",
        "Invalid username or password" in output,
    )
    assert "Invalid username or password." in output


def test_blank_username_reprompts(cli, rec):
    _, output = cli("", *ADMIN_CREDS)
    rec(
        "terminal/app.py::login",
        "'' then tino",
        "asks again, then logs in",
        ("Please enter your username" in output, "Welcome, Tino" in output),
    )
    assert "Please enter your username" in output
    assert "Welcome, Tino Joseph" in output


def test_inactive_user_cannot_log_in(cli, rec):
    user_service().deactivate_user(4)
    _, output = cli("alex", PASSWORD)
    rec("terminal/app.py::login", "deactivated user alex", "refused", "Welcome" in output)
    assert "Invalid username or password." in output
    assert "Welcome" not in output


def test_invalid_main_menu_inputs_reprompt(cli, rec):
    _, output = cli(*ADMIN_CREDS, "99", "abc", "")
    rec(
        "terminal/ui.py::run_menu",
        "99, abc, empty",
        "error message each time",
        output.count("Please enter a number from 0 to 5"),
    )
    assert output.count("Please enter a number from 0 to 5, or x to exit.") == 3


def test_b_cancels_mid_flow(cli, rec):
    _, output = cli(*ADMIN_CREDS, "1", "4", "newuser", "b")
    rec(
        "terminal/ui.py::ask / run_action",
        "create user, then b",
        "Cancelled, nothing saved",
        ("Cancelled." in output, len(user_service().list_users())),
    )
    assert "Cancelled." in output
    assert len(user_service().list_users()) == 5


def test_submenu_back_and_exit(cli, rec):
    exit_code, output = cli(*ADMIN_CREDS, "1", "0", "3", "x")
    rec(
        "terminal/ui.py::run_menu",
        "submenu, 0 back, submenu, x",
        "back to main menu, then exit",
        (exit_code, "Roles and permissions" in output),
    )
    assert exit_code == 0
    assert "Roles and permissions\n=====" in output
    assert "Goodbye." in output


def test_required_int_prompt_retries_bad_input(cli, rec):
    _, output = cli(*ADMIN_CREDS, "1", "3", "", "abc", "3")
    rec(
        "terminal/ui.py::ask_int",
        "'' then 'abc' then 3",
        "two prompts to retry, then user 3",
        ("required" in output, "whole number" in output, "Franklin Nosike" in output),
    )
    assert "This field is required" in output
    assert "Please enter a whole number." in output
    assert "Franklin Nosike" in output


def test_list_users_shows_seeded_accounts(cli, rec):
    _, output = cli(*ADMIN_CREDS, "1", "1")
    rec(
        "terminal/admin.py::list_users -> UserService.list_users",
        "menu 1,1",
        "5 seeded users",
        "5 record(s)" in output,
    )
    assert "5 record(s)" in output
    assert all(name in output for name in ("tino", "win", "franklin", "alex", "rohit"))


def test_search_users_filters_by_role(cli, rec):
    _, output = cli(*ADMIN_CREDS, "1", "2", "", "Employee", "")
    rec("terminal/admin.py::search_users", "role=Employee", "franklin and alex only", "2 record(s)" in output)
    matching_section = output.split("-- Search users (#24) --")[1].split("Status (Enter for any)")[1]
    assert "2 record(s)" in matching_section
    assert "franklin" in matching_section
    assert "alex" in matching_section
    assert "tino" not in matching_section


def test_create_user_succeeds(cli, rec):
    _, output = cli(
        *ADMIN_CREDS,
        "1",
        "4",
        "sam",
        "Sam Leaver",
        "sam@example.com",
        "Employee",
        "E003",
        "Secur3pass",
        "Secur3pass",
    )
    created = user_service().get_by_username("sam")
    rec(
        "terminal/admin.py::create_user -> UserService.create_user",
        "sam, Employee, E003",
        "created with id 6",
        (created and created.user_id, "Created user 6" in output),
    )
    assert "Created user 6 (sam, Employee)." in output
    assert created.employee_id == "E003"


def test_create_user_retries_on_password_mismatch(cli, rec):
    _, output = cli(
        *ADMIN_CREDS,
        "1",
        "4",
        "sam",
        "Sam Leaver",
        "sam@example.com",
        "Auditor",
        "",
        "Secur3pass",
        "Different1",
        "Secur3pass",
        "Secur3pass",
    )
    rec("terminal/ui.py::ask_secret", "mismatched repeat", "asks again", "do not match" in output)
    assert "The passwords do not match" in output
    assert "Created user 6" in output


@pytest.mark.parametrize(
    ("email", "password", "expected_error"),
    [
        ("not-an-email", "Secur3pass", "email: value is not a valid email address"),
        ("sam@example.com", "lettersonly", "letter and one number"),
        ("franklin@example.com", "Secur3pass", "email address is already in use"),
    ],
    ids=["bad-email", "weak-password", "duplicate-email"],
)
def test_create_user_rejects_invalid_inputs(cli, rec, email, password, expected_error):
    _, output = cli(*ADMIN_CREDS, "1", "4", "sam", "Sam Leaver", email, "Auditor", "", password, password)
    last_error = output.split("Error: ")[-1].splitlines()[0] if "Error: " in output else "no error"
    rec("terminal/admin.py::create_user", f"email={email}, password={password}", expected_error, last_error)
    assert "Error:" in output
    assert expected_error in output
    assert user_service().get_by_username("sam") is None


def test_edit_user_preserves_unmodified_fields(cli, rec):
    _, output = cli(*ADMIN_CREDS, "1", "5", "3", "", "Franklin N. Nosike", "", "")
    updated = user_service().get_user(3)
    rec(
        "terminal/admin.py::edit_user -> UserService.update_user",
        "change full name only",
        "name changed, rest kept",
        (updated.full_name, updated.email, updated.role),
    )
    assert updated.full_name == "Franklin N. Nosike"
    assert updated.email == "franklin@example.com"
    assert updated.role == "Employee"


def test_edit_user_blocks_duplicate_email(cli, rec):
    _, output = cli(*ADMIN_CREDS, "1", "5", "4", "", "", "franklin@example.com", "")
    rec(
        "terminal/admin.py::edit_user",
        "alex -> franklin's email",
        "Error: already in use",
        "already in use" in output,
    )
    assert "Error: That email address is already in use." in output


def test_cannot_deactivate_own_account(cli, rec):
    _, output = cli(*ADMIN_CREDS, "1", "6", "1")
    rec(
        "terminal/admin.py::deactivate_user",
        "own id 1",
        "refused",
        "cannot deactivate your own" in output,
    )
    assert "Error: You cannot deactivate your own account." in output
    assert user_service().get_user(1).active


def test_deactivate_user_with_confirmation(cli, rec):
    _, output = cli(*ADMIN_CREDS, "1", "6", "4", "y")
    rec(
        "terminal/admin.py::deactivate_user -> UserService.deactivate_user",
        "user 4, confirm y",
        "alex inactive",
        user_service().get_user(4).active,
    )
    assert "alex is now inactive" in output
    assert user_service().get_user(4).active is False


def test_deactivate_user_defaults_to_cancel(cli, rec):
    _, output = cli(*ADMIN_CREDS, "1", "6", "4", "")
    rec(
        "terminal/admin.py::deactivate_user",
        "user 4, Enter (default No)",
        "cancelled",
        user_service().get_user(4).active,
    )
    assert "Cancelled." in output
    assert user_service().get_user(4).active is True


def test_assign_role_updates_user(cli, rec):
    _, output = cli(*ADMIN_CREDS, "1", "7", "5", "Asset Manager")
    rec(
        "terminal/admin.py::assign_role -> UserService.assign_role",
        "user 5 -> Asset Manager",
        "role changed",
        user_service().get_user(5).role,
    )
    assert "rohit is now a Asset Manager." in output
    assert user_service().get_user(5).role == "Asset Manager"


def test_view_missing_user_shows_error(cli, rec):
    _, output = cli(*ADMIN_CREDS, "1", "3", "42")
    rec("terminal/admin.py::_pick_user", "id 42", "Error: no user", "No user account has ID 42" in output)
    assert "Error: No user account has ID 42." in output


def test_reset_password_allows_new_login(cli, rec):
    _, output = cli(
        *ADMIN_CREDS,
        "1",
        "8",
        "3",
        "NewPassw0rd",
        "NewPassw0rd",
        "0",
        "0",
        "franklin",
        "NewPassw0rd",
    )
    rec(
        "terminal/admin.py::reset_password -> UserService.set_password",
        "franklin -> NewPassw0rd",
        "franklin can log in with it",
        "Welcome, Franklin" in output,
    )
    assert "Password updated for franklin." in output
    assert "Welcome, Franklin Nosike" in output


def test_update_role_permissions(cli, rec):
    _, output = cli(*ADMIN_CREDS, "3", "1", "2", "Auditor", "audit:read, audit:report")
    rec(
        "terminal/admin.py::update_permissions",
        "Auditor -> audit:read, audit:report",
        "permissions replaced",
        "Auditor now has: audit:read, audit:report" in output,
    )
    assert "asset:create" in output
    assert "Auditor now has: audit:read, audit:report" in output


def test_add_category_and_reject_bad_code(cli, rec):
    _, output = cli(
        *ADMIN_CREDS,
        "4",
        "2",
        "Docking Station",
        "DOCK",
        "",
        "2",
        "Bad",
        "BAD CODE!",
        "",
        "1",
        "4",
    )
    rec(
        "terminal/admin.py::add_category",
        "DOCK ok, then 'BAD CODE!'",
        "first added, second rejected",
        ("Added category" in output, "should match pattern" in output),
    )
    assert "Added category 5: Docking Station (DOCK)." in output
    assert "Error: code: String should match pattern" in output
    assert "Available" in output.split("-- List asset statuses --")[1]


def test_update_category_status_and_description(cli, rec):
    _, output = cli(*ADMIN_CREDS, "4", "3", "1", "", "Laptops and notebooks", "Inactive")
    rec(
        "terminal/admin.py::update_category",
        "category 1 description + Inactive",
        "saved, inactive",
        "active: False" in output,
    )
    assert "Saved category 1: Laptop (active: False)." in output