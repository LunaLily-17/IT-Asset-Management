"""Symbolic execution tests for the other System Admin functions (not part of stories #20-#28).

For each function, Z3 finds one input for each different path through the code.
The real function is then run with that input and the result is checked,
along with the lines that ran.
"""

from tj158.test.accounts import Accounts


class AdminFunctionPaths(Accounts):
    def check(self, name):
        from tj158.test.whitebox.admin_function_paths import symbolic

        symbolic(self, name)
        self.assertEqual(self.trace["function"], name)
        self.assertEqual(self.trace["runs"][-1]["result"], "unsat")

    # ---- user_service.py ---------------------------------------------------
    def test_sy_list_users(self):
        """SA-SY-101 symbolic list_users • demo data and empty data worked out by Z3 and then run on the real code."""
        self.check("list_users")

    def test_sy_get_user(self):
        """SA-SY-102 symbolic get_user • existing, missing and non-numeric IDs."""
        self.check("get_user")

    def test_sy_get_by_username(self):
        """SA-SY-103 symbolic get_by_username • exact, upper-case, unknown and None usernames."""
        self.check("get_by_username")

    def test_sy_set_password(self):
        """SA-SY-104 symbolic set_password (reset password) • missing user, weak and valid passwords."""
        self.check("set_password")

    def test_sy_unlock_user(self):
        """SA-SY-105 symbolic unlock_user • missing user and locked account paths."""
        self.check("unlock_user")

    def test_sy_list_locked_users(self):
        """SA-SY-106 symbolic list_locked_users • none, current and expired locks."""
        self.check("list_locked_users")

    # ---- auth_service.py ---------------------------------------------------
    def test_sy_hash_password(self):
        """SA-SY-107 symbolic hash_password • random salt and caller-supplied salt."""
        self.check("hash_password")

    def test_sy_verify_password(self):
        """SA-SY-108 symbolic verify_password • missing, foreign, malformed, matching and wrong hashes."""
        self.check("verify_password")

    def test_sy_create_access_token(self):
        """SA-SY-109 symbolic create_access_token • omitted and given issue time."""
        self.check("create_access_token")

    def test_sy_decode_access_token(self):
        """SA-SY-110 symbolic decode_access_token • malformed, bad signature, unreadable, incomplete, expired, valid."""
        self.check("decode_access_token")

    def test_sy_resolve_user_from_token(self):
        """SA-SY-111 symbolic resolve_user_from_token • invalid token, unknown, active and inactive user."""
        self.check("resolve_user_from_token")

    def test_sy_is_account_locked(self):
        """SA-SY-112 symbolic _is_locked • never locked, expired, ending now and active locks."""
        self.check("is_account_locked")

    # ---- system_admin_service.py -------------------------------------------
    def test_sy_seed_reference_data(self):
        """SA-SY-113 symbolic seed_reference_data • adding the default data on first run and a second run that does not add anything new."""
        self.check("seed_reference_data")

    def test_sy_get_all_roles(self):
        """SA-SY-114 symbolic get_all_roles • default roles and empty role table."""
        self.check("get_all_roles")

    def test_sy_get_role_permissions(self):
        """SA-SY-115 symbolic get_role_permissions • known and unknown role."""
        self.check("get_role_permissions")

    def test_sy_update_role_permissions(self):
        """SA-SY-116 symbolic update_role_permissions • unknown role, unknown permission, valid and duplicate lists."""
        self.check("update_role_permissions")

    def test_sy_get_asset_categories(self):
        """SA-SY-117 symbolic get_asset_categories • default and empty category tables."""
        self.check("get_asset_categories")

    def test_sy_create_asset_category(self):
        """SA-SY-118 symbolic create_asset_category • new code, duplicate code and empty table."""
        self.check("create_asset_category")

    def test_sy_update_asset_category(self):
        """SA-SY-119 symbolic update_asset_category • missing category, rename and no-change update."""
        self.check("update_asset_category")

    def test_sy_get_asset_statuses(self):
        """SA-SY-120 symbolic get_asset_statuses • fixed status list."""
        self.check("get_asset_statuses")

    def test_sy_list_backups(self):
        """SA-SY-121 symbolic list_backups • no folder, good backups, damaged and incomplete files skipped."""
        self.check("list_backups")

    def test_sy_validate_backup(self):
        """SA-SY-122 symbolic validate_backup • root, sections, collection, checksum and valid paths."""
        self.check("validate_backup")

    def test_sy_read_backup(self):
        """SA-SY-123 symbolic _read_backup • malformed ID, unknown ID, valid and damaged file."""
        self.check("read_backup")
