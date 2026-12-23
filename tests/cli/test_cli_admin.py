"""CLI tests for System Administrator user, role, security, and reference workflows."""

from datetime import datetime, timedelta, timezone

import pytest

from database.user_repository import UserRepository
from services import auth_service
from services.user_service import UserService
from terminal import app
from tests_support import PASSWORD

ADMIN_CREDENTIALS = ("tino", PASSWORD)
EMPLOYEE_CREDENTIALS = ("franklin", PASSWORD)


def _user_service() -> UserService:
    return UserService(UserRepository())


def test_empty_database_prompts_to_seed(data_dir, monkeypatch, capsys, rec):
    monkeypatch.setattr("builtins.input", lambda prompt="": (_ for _ in ()).throw(EOFError))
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
    exit_code, output = cli(*ADMIN_CREDENTIALS, "0", "x")
    rec(
        "terminal/app.py::login, main",
        "tino / valid password, 0, x",
        "admin menu, logged out, exit 0",
        (exit_code, "System Administrator - Tino Joseph" in output, "Logged out tino" in output),
    )
    assert exit_code == 0
    assert "System Administrator - Tino Joseph" in output
    assert "Logged out tino." in output
    assert output.rstrip().endswith("Goodbye.")


def test_login_rejects_wrong_password(cli, rec):
    _, output = cli("tino", "wrong-pass")
    rec(
        "terminal/app.py::login -> auth_service.authenticate",
        "tino / wrong password",
        "Invalid username or password",
        "Invalid username or password" in output,
    )
    assert "Invalid username or password." in output
    assert "Welcome" not in output


def test_login_uses_generic_error_for_unknown_user(cli, rec):
    _, output = cli("nobody", "whatever1")
    rec(
        "terminal/app.py::login",
        "unknown user",
        "generic message (no user enumeration)",
        "Invalid username or password" in output,
    )
    assert "Invalid username or password." in output


def test_login_reprompts_on_blank_username(cli, rec):
    _, output = cli("", *ADMIN_CREDENTIALS)
    rec(
        "terminal/app.py::login",
        "blank username then tino",
        "re-prompts, then logs in",
        ("Please enter your username" in output, "Welcome, Tino" in output),
    )
    assert "Please enter your username" in output
    assert "Welcome, Tino Joseph" in output


def test_login_rejects_inactive_user(cli, rec):
    _user_service().deactivate_user(4)
    _, output = cli("alex", PASSWORD)
    rec("terminal/app.py::login", "deactivated user alex", "refused", "Welcome" in output)
    assert "Invalid username or password." in output
    assert "Welcome" not in output


def test_invalid_main_menu_inputs_reprompt(cli, rec):
    _, output = cli(*ADMIN_CREDENTIALS, "99", "abc", "")
    rec(
        "terminal/ui.py::run_menu",
        "99, abc, blank",
        "error message each time",
        output.count("Please enter a number from 0 to 5"),
    )
    assert output.count("Please enter a number from 0 to 5, or x to exit.") == 3


def test_cancelling_mid_action_discards_changes(cli, rec):
    _, output = cli(*ADMIN_CREDENTIALS, "1", "4", "newuser", "b")
    rec(
        "terminal/ui.py::ask / run_action",
        "create user, then cancel with b",
        "Cancelled, nothing saved",
        ("Cancelled." in output, len(_user_service().list_users())),
    )
    assert "Cancelled." in output
    assert len(_user_service().list_users()) == 5


def test_submenu_back_and_exit(cli, rec):
    exit_code, output = cli(*ADMIN_CREDENTIALS, "1", "0", "3", "x")
    rec(
        "terminal/ui.py::run_menu",
        "submenu, 0 back, submenu, x",
        "back to main menu, then exit",
        (exit_code, "Roles and permissions" in output),
    )
    assert exit_code == 0
    assert "Roles and permissions\n=====" in output
    assert "Goodbye." in output


def test_required_int_field_reprompts_invalid_inputs(cli, rec):
    _, output = cli(*ADMIN_CREDENTIALS, "1", "3", "", "abc", "3")
    rec(
        "terminal/ui.py::ask_int",
        "blank then 'abc' then 3",
        "two retry prompts, then user 3",
        ("required" in output, "whole number" in output, "Franklin Nosike" in output),
    )
    assert "This field is required" in output
    assert "Please enter a whole number." in output
    assert "Franklin Nosike" in output


def test_list_users_shows_seeded_accounts(cli, rec):
    _, output = cli(*ADMIN_CREDENTIALS, "1", "1")
    rec(
        "terminal/admin.py::list_users -> UserService.list_users",
        "menu 1,1",
        "5 seeded users",
        "5 record(s)" in output,
    )
    assert "5 record(s)" in output
    for username in ("tino", "win", "franklin", "alex", "rohit"):
        assert username in output


def test_search_users_filters_by_role(cli, rec):
    _, output = cli(*ADMIN_CREDENTIALS, "1", "2", "", "Employee", "")
    rec(
        "terminal/admin.py::search_users",
        "role=Employee",
        "franklin and alex only",
        "2 record(s)" in output,
    )
    section = output.split("-- Search users --")[1].split("Status (Enter for any)")[1]
    assert "2 record(s)" in section
    assert "franklin" in section
    assert "alex" in section
    assert "tino" not in section


def test_create_user_succeeds(cli, rec):
    _, output = cli(
        *ADMIN_CREDENTIALS,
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
    created = _user_service().get_by_username("sam")
    rec(
        "terminal/admin.py::create_user -> UserService.create_user",
        "sam, Employee, E003",
        "created with id 6",
        (created and created.user_id, "Created user 6" in output),
    )
    assert "Created user 6 (sam, Employee)." in output
    assert created.employee_id == "E003"


def test_create_user_reprompts_on_password_mismatch(cli, rec):
    _, output = cli(
        *ADMIN_CREDENTIALS,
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
    rec("terminal/ui.py::ask_secret", "mismatched repeat", "re-prompts", "do not match" in output)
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
def test_create_user_rejects_invalid_input(cli, rec, email, password, expected_error):
    _, output = cli(
        *ADMIN_CREDENTIALS,
        "1",
        "4",
        "sam",
        "Sam Leaver",
        email,
        "Auditor",
        "",
        password,
        password,
    )
    actual_error = output.split("Error: ")[-1].splitlines()[0] if "Error: " in output else "no error"
    rec("terminal/admin.py::create_user", f"email={email}, password={password}", expected_error, actual_error)
    assert "Error:" in output
    assert expected_error in output
    assert _user_service().get_by_username("sam") is None


def test_edit_user_preserves_unmodified_fields(cli, rec):
    _, output = cli(*ADMIN_CREDENTIALS, "1", "5", "3", "", "Franklin N. Nosike", "", "")
    user = _user_service().get_user(3)
    rec(
        "terminal/admin.py::edit_user -> UserService.update_user",
        "update full name only",
        "name updated, other fields unchanged",
        (user.full_name, user.email, user.role),
    )
    assert user.full_name == "Franklin N. Nosike"
    assert user.email == "franklin@example.com"
    assert user.role == "Employee"


def test_edit_user_rejects_duplicate_email(cli, rec):
    _, output = cli(*ADMIN_CREDENTIALS, "1", "5", "4", "", "", "franklin@example.com", "")
    rec(
        "terminal/admin.py::edit_user",
        "alex -> franklin's email",
        "Error: already in use",
        "already in use" in output,
    )
    assert "Error: That email address is already in use." in output


def test_admin_cannot_deactivate_own_account(cli, rec):
    _, output = cli(*ADMIN_CREDENTIALS, "1", "6", "1")
    rec(
        "terminal/admin.py::deactivate_user",
        "own id 1",
        "refused",
        "cannot deactivate your own" in output,
    )
    assert "Error: You cannot deactivate your own account." in output
    assert _user_service().get_user(1).active


def test_deactivate_user_when_confirmed(cli, rec):
    _, output = cli(*ADMIN_CREDENTIALS, "1", "6", "4", "y")
    rec(
        "terminal/admin.py::deactivate_user -> UserService.deactivate_user",
        "user 4, confirm y",
        "alex inactive",
        _user_service().get_user(4).active,
    )
    assert "alex is now inactive" in output
    assert _user_service().get_user(4).active is False


def test_deactivate_user_defaults_to_cancel(cli, rec):
    _, output = cli(*ADMIN_CREDENTIALS, "1", "6", "4", "")
    rec(
        "terminal/admin.py::deactivate_user",
        "user 4, Enter (default No)",
        "cancelled",
        _user_service().get_user(4).active,
    )
    assert "Cancelled." in output
    assert _user_service().get_user(4).active is True


def test_assign_user_role(cli, rec):
    _, output = cli(*ADMIN_CREDENTIALS, "1", "7", "5", "Asset Manager")
    rec(
        "terminal/admin.py::assign_role -> UserService.assign_role",
        "user 5 -> Asset Manager",
        "role updated",
        _user_service().get_user(5).role,
    )
    assert "rohit is now a Asset Manager." in output
    assert _user_service().get_user(5).role == "Asset Manager"


def test_admin_create_and_list_backups(cli, rec):
    _, output = cli(*ADMIN_CREDENTIALS, "5", "2", "1", "2", "0", "0")
    rec(
        "terminal/admin.py::create_backup, list_backups",
        "list (none yet), create a backup, list again",
        "empty list, backup created, backup listed",
        ("Backup BKP-" in output, output.count("BKP-")),
    )
    assert "(no records)" in output.split("-- List backups --")[1].split("Backup and restore")[0]
    assert "Backup BKP-" in output
    assert "created (5 users" in output
    assert "1 record(s)" in output.split("-- List backups --")[2]


def test_admin_backups_never_overwrite_each_other(cli, rec, seeded):
    _, output = cli(*ADMIN_CREDENTIALS, "5", "1", "1", "2", "0", "0")
    files = sorted(path.name for path in (seeded / "backups").glob("BKP-*.json"))
    rec(
        "services/system_admin_service.py::create_backup",
        "create two backups one after the other",
        "two separate backup files",
        len(files),
    )
    assert output.count("created (5 users") == 2
    assert len(files) == 2
    assert files[0] != files[1]


def test_admin_backup_failure_is_reported(cli, rec, monkeypatch):
    from services import system_admin_service

    def disk_full(*_args, **_kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(system_admin_service, "create_backup", disk_full)
    exit_code, output = cli(*ADMIN_CREDENTIALS, "5", "1", "0", "0")
    rec(
        "terminal/admin.py::create_backup (failure)",
        "saving the backup fails",
        "failure reported, app keeps running",
        "Something went wrong" in output,
    )
    assert "Something went wrong (OSError: disk full)" in output
    assert "Backup BKP-" not in output
    assert exit_code == 0


def test_admin_backup_and_restore(cli, rec):
    _, output = cli(
        *ADMIN_CREDENTIALS,
        "5", "1", "0",
        "1", "4", "sam", "Sam Leaver", "sam@example.com", "Auditor", "",
        "Secur3pass", "Secur3pass", "0",
        "5", "3", "1", "RESTORE",
    )
    sam = _user_service().get_by_username("sam")
    rec(
        "terminal/admin.py::create_backup, restore_backup",
        "backup, add sam, restore",
        "sam removed by restore",
        (sam is None, "Restored BKP" in output),
    )
    assert "Backup BKP-" in output
    assert "Restored BKP-" in output
    assert "Safety backup: BKP-" in output
    assert sam is None


def test_admin_restore_needs_typed_confirmation(cli, rec):
    _, output = cli(*ADMIN_CREDENTIALS, "5", "1", "3", "1", "restore")
    rec(
        "terminal/admin.py::restore_backup",
        "confirmation typed in lower case",
        "cancelled",
        "Cancelled." in output,
    )
    assert "Cancelled." in output
    assert "Restored" not in output


def test_admin_restore_refuses_damaged_backup(cli, rec, seeded):
    import json

    cli(*ADMIN_CREDENTIALS, "5", "1", "0", "0")
    backup_file = next((seeded / "backups").glob("BKP-*.json"))
    document = json.loads(backup_file.read_text())
    document["db"]["employees"]["E9"] = {"employee_id": "E9"}
    backup_file.write_text(json.dumps(document))

    _, output = cli(*ADMIN_CREDENTIALS, "5", "3", "1", "RESTORE", "0", "0")
    rec(
        "terminal/admin.py::restore_backup",
        "restore a backup whose contents were edited",
        "error shown, nothing restored",
        "checksum does not match" in output,
    )
    assert "Error: Backup checksum does not match" in output
    assert "Restored BKP" not in output


def test_admin_restore_with_no_backups(cli, rec):
    _, output = cli(*ADMIN_CREDENTIALS, "5", "3", "0", "0")
    rec(
        "terminal/admin.py::restore_backup",
        "restore when no backup exists",
        "empty list, back to menu",
        "(no records)" in output,
    )
    assert "(no records)" in output.split("-- Restore from a backup --")[1]
    assert "Type RESTORE" not in output
