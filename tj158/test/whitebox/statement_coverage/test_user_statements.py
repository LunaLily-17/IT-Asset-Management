"""ST01–ST08: successful System Administrator paths through the terminal and services."""
from services import system_admin_service as admin


def test_st01_admin_menu_lists_sections(cli):
    _, output = cli("0")
    for label in ("User accounts", "Login security", "Roles and permissions", "Reference data", "Backup and restore"):
        assert label in output


def test_st02_roles_and_permissions_view(cli):
    _, output = cli("3", "1", "0", "0")
    assert "asset:create" in output and "system:backup" in output


def test_st03_change_permissions(cli):
    _, output = cli("3", "2", "Auditor", "audit:read, audit:export", "0", "0")
    assert "Auditor now has: audit:export, audit:read" in output
    assert admin.get_role_permissions("Auditor")["permissions"] == ["audit:export", "audit:read"]


def test_st04_reference_data(cli):
    _, output = cli("4", "1", "2", "Tablet", "TAB", "Tablet computers", "4", "3", "5", "Slate", "", "Inactive", "4", "4", "0", "0")
    assert "Laptop" in output
    assert "Added category 5: Tablet (TAB)." in output
    assert "Saved category 5: Slate (active: False)." in output
    assert "Disposed" in output


def test_st05_reset_password_and_login(cli, users):
    _, output = cli("1", "8", "4", "Newpass123", "Newpass123", "0", "0")
    assert "Password updated for alex." in output


def test_st06_locked_accounts_and_unlock(cli, users):
    _, output = cli("2", "1", "2", "4", "0", "0")
    assert "Accounts lock for 15 minutes after 5 failed logins." in output
    assert "alex is unlocked." in output


def test_st07_backup_listing(cli):
    _, output = cli("5", "1", "5", "2", "0", "0")
    assert "Backup BKP-" in output
    assert "1 record(s)" in output


def test_st08_seed_reference_data_is_idempotent(seeded):
    before = dict(db_json_roles())
    admin.seed_reference_data()
    assert dict(db_json_roles()) == before


def db_json_roles():
    from database import db_json
    return db_json.DB["role_permissions"]


def test_st09_category_description_and_no_changes(cli):
    _, output = cli("4", "3", "1", "", "Portable computers", "", "4", "3", "1", "", "", "", "0", "0")
    assert "Saved category 1: Laptop" in output
    assert "Nothing to change." in output
    assert admin.get_asset_categories()[0]["description"] == "Portable computers"


def test_st10_blank_and_cancelled_password_prompt(cli, users):
    _, output = cli("1", "8", "4", "", "Newpass123", "Newpass123", "0", "0")
    assert "A password is required" in output
    assert "Password updated for alex." in output
