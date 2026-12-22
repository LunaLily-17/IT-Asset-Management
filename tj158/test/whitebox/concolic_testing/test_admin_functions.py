"""Concolic tests for the other System Admin functions (not part of stories #20-#28).

For each function, the test starts with one real input and runs the real code.
Z3 then flips one if-check at a time to find inputs for the other paths,
and those inputs are run as well, until every path has been tried.
"""

from tj158.test.accounts import Accounts


class AdminFunctionPaths(Accounts):
    def check(self, name):
        from tj158.test.whitebox.admin_function_paths import concolic

        concolic(self, name)
        self.assertEqual(self.trace["function"], name)
        self.assertEqual(self.trace["runs"][0]["from"], "seed")
        self.assertTrue(all(run["flips"] is not None for run in self.trace["runs"]))

    # ---- user_service.py ---------------------------------------------------
    def test_co_list_users(self):
        """SA-CO-101 concolic list_users • demo data and empty data worked out by Z3 and then run on the real code."""
        self.check("list_users")

    def test_co_get_user(self):
        """SA-CO-102 concolic get_user • existing, missing and non-numeric IDs."""
        self.check("get_user")

    def test_co_get_by_username(self):
        """SA-CO-103 concolic get_by_username • exact, upper-case, unknown and None usernames."""
        self.check("get_by_username")

    def test_co_set_password(self):
        """SA-CO-104 concolic set_password (reset password) • missing user, weak and valid passwords."""
        self.check("set_password")

    def test_co_unlock_user(self):
        """SA-CO-105 concolic unlock_user • missing user and locked account paths."""
        self.check("unlock_user")

    def test_co_list_locked_users(self):
        """SA-CO-106 concolic list_locked_users • none, current and expired locks."""
        self.check("list_locked_users")

    # ---- auth_service.py ---------------------------------------------------
    def test_co_hash_password(self):
        """SA-CO-107 concolic hash_password • random salt and caller-supplied salt."""
        self.check("hash_password")

    def test_co_verify_password(self):
        """SA-CO-108 concolic verify_password • missing, foreign, malformed, matching and wrong hashes."""
        self.check("verify_password")

    def test_co_create_access_token(self):
        """SA-CO-109 concolic create_access_token • omitted and given issue time."""
        self.check("create_access_token")

    def test_co_decode_access_token(self):
        """SA-CO-110 concolic decode_access_token • malformed, bad signature, unreadable, incomplete, expired, valid."""
        self.check("decode_access_token")

    def test_co_resolve_user_from_token(self):
        """SA-CO-111 concolic resolve_user_from_token • invalid token, unknown, active and inactive user."""
        self.check("resolve_user_from_token")

    def test_co_is_account_locked(self):
        """SA-CO-112 concolic _is_locked • never locked, expired, ending now and active locks."""
        self.check("is_account_locked")

    # ---- system_admin_service.py -------------------------------------------
    def test_co_seed_reference_data(self):
        """SA-CO-113 concolic seed_reference_data • adding the default data on first run and a second run that does not add anything new."""
        self.check("seed_reference_data")

    def test_co_get_all_roles(self):
        """SA-CO-114 concolic get_all_roles • default roles and empty role table."""
        self.check("get_all_roles")

    def test_co_get_role_permissions(self):
        """SA-CO-115 concolic get_role_permissions • known and unknown role."""
        self.check("get_role_permissions")

    def test_co_update_role_permissions(self):
        """SA-CO-116 concolic update_role_permissions • unknown role, unknown permission, valid and duplicate lists."""
        self.check("update_role_permissions")

    def test_co_get_asset_categories(self):
        """SA-CO-117 concolic get_asset_categories • default and empty category tables."""
        self.check("get_asset_categories")

    def test_co_create_asset_category(self):
        """SA-CO-118 concolic create_asset_category • new code, duplicate code and empty table."""
        self.check("create_asset_category")

    def test_co_update_asset_category(self):
        """SA-CO-119 concolic update_asset_category • missing category, rename and no-change update."""
        self.check("update_asset_category")

    def test_co_get_asset_statuses(self):
        """SA-CO-120 concolic get_asset_statuses • fixed status list."""
        self.check("get_asset_statuses")

    def test_co_list_backups(self):
        """SA-CO-121 concolic list_backups • no folder, good backups, damaged and incomplete files skipped."""
        self.check("list_backups")

    def test_co_validate_backup(self):
        """SA-CO-122 concolic validate_backup • root, sections, collection, checksum and valid paths."""
        self.check("validate_backup")

    def test_co_read_backup(self):
        """SA-CO-123 concolic _read_backup • malformed ID, unknown ID, valid and damaged file."""
        self.check("read_backup")
