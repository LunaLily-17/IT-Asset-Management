"""Terminal menu for System Administrator workflows."""

from datetime import datetime, timezone

from models.system_admin_schema import (
    AssetCategoryCreate,
    AssetCategoryUpdate,
    PasswordReset,
    PermissionUpdate,
    Role,
    UserCreate,
    UserUpdate,
)
from services import system_admin_service as admin

from .ui import (
    Back,
    ask,
    ask_choice,
    ask_int,
    ask_list,
    ask_secret,
    ask_yes_no,
    details,
    out,
    run_menu,
    table,
)

ROLES = [role.value for role in Role]

USER_COLUMNS = [
    ("user_id", "ID"),
    ("username", "Username"),
    ("full_name", "Name"),
    ("role", "Role"),
    ("active", "Active"),
    ("employee_id", "Emp ID"),
    ("locked_until", "Locked until"),
]

USER_FIELDS = [
    ("user_id", "User ID"),
    ("username", "Username"),
    ("full_name", "Full name"),
    ("email", "Email"),
    ("role", "Role"),
    ("active", "Active"),
    ("employee_id", "Employee ID"),
    ("failed_login_attempts", "Failed logins"),
    ("locked_until", "Locked until"),
    ("last_login_at", "Last login"),
]


class AdminMenu:
    """Interactive CLI menus for System Administrators.

    Passes `actor_id` as `performed_by` to mutations so audit entries record
    who made the change.
    """

    def __init__(self, session, users):
        self.session = session
        self.users = users
        self.actor_id = session["user_id"]

    def run(self):
        run_menu(
            f"System Administrator - {self.session['full_name']}",
            [
                ("User accounts", self.user_menu),
                ("Login security (locked accounts)", self.security_menu),
                ("Roles and permissions", self.roles_menu),
                ("Reference data (asset categories, statuses)", self.reference_menu),
                ("Backup and restore", self.backup_menu),
            ],
            top_level=True,
        )

    # ---- User accounts -------------------------------------------------

    def user_menu(self):
        run_menu(
            "User accounts",
            [
                ("List all users", self.list_users),
                ("Search users", self.search_users),
                ("View a user", self.view_user),
                ("Create a user account", self.create_user),
                ("Edit a user account", self.edit_user),
                ("Deactivate a user account", self.deactivate_user),
                ("Assign a role", self.assign_role),
                ("Reset a user's password", self.reset_password),
            ],
        )

    def _pick_user(self):
        user_id = ask_int("User ID (see 'List all users')", minimum=1)
        user = self.users.get_user(user_id)
        if user is None:
            raise LookupError(f"No user account has ID {user_id}.")
        return user

    def _public_user_rows(self, users):
        return [user.to_public_dict() for user in users]

    def list_users(self):
        table(self._public_user_rows(self.users.list_users()), USER_COLUMNS)

    def search_users(self):
        text = ask("Name, username or email contains", required=False)
        role = ask_choice("Role (Enter for any)", ROLES, required=False)
        status = ask_choice("Status (Enter for any)", ["Active", "Inactive"], required=False)
        active = None if status is None else status == "Active"
        found = self.users.search_users(search=text, role=role, active=active)
        table(self._public_user_rows(found), USER_COLUMNS)

    def view_user(self):
        details(self._pick_user().to_public_dict(), USER_FIELDS)

    def create_user(self):
        """Prompt for new account details and create the user."""
        username = ask("Username (3-50 characters)")
        full_name = ask("Full name")
        email = ask("Email")
        role = ask_choice("Role", ROLES)
        employee_id = ask("Employee ID (e.g. E002)", required=role == "Employee")
        out("Password: at least 8 characters with a letter and a number.")
        password = ask_secret("Password", confirm=True)

        data = UserCreate(
            username=username,
            full_name=full_name,
            email=email,
            role=role,
            password=password,
            employee_id=employee_id,
        )
        user = self.users.create_user(
            data.username,
            data.full_name,
            str(data.email),
            data.role.value,
            password=data.password,
            employee_id=data.employee_id,
            performed_by=self.actor_id,
        )
        out(f"  Created user {user.user_id} ({user.username}, {user.role}).")

    def edit_user(self):
        user = self._pick_user()
        out("Press Enter to keep the current value.")
        data = UserUpdate(
            username=ask("Username", default=user.username),
            full_name=ask("Full name", default=user.full_name),
            email=ask("Email", default=user.email),
            role=ask_choice("Role", ROLES, default=user.role),
        )
        updated = self.users.update_user(
            user.user_id,
            data.username,
            data.full_name,
            str(data.email),
            data.role.value,
            performed_by=self.actor_id,
        )
        out(f"  Saved changes to user {updated.user_id} ({updated.username}).")

    def deactivate_user(self):
        """Disable login access while keeping the user record for audit history."""
        user = self._pick_user()
        if str(user.user_id) == str(self.actor_id):
            raise ValueError("You cannot deactivate your own account.")
        if not ask_yes_no(
            f"Deactivate {user.username} ({user.full_name})? The record is kept",
            default=False,
        ):
            raise Back()
        self.users.deactivate_user(user.user_id, performed_by=self.actor_id)
        out(f"  {user.username} is now inactive and can no longer log in.")

    def assign_role(self):
        user = self._pick_user()
        out(f"Current role: {user.role}")
        role = ask_choice("New role", ROLES)
        self.users.assign_role(user.user_id, role, performed_by=self.actor_id)
        out(f"  {user.username} is now a {role}.")

    def reset_password(self):
        user = self._pick_user()
        secret = ask_secret(f"New password for {user.username}", confirm=True)
        password = PasswordReset(password=secret).password
        self.users.set_password(user.user_id, password, performed_by=self.actor_id)
        out(f"  Password updated for {user.username}.")

    # ---- Login security ------------------------------------------------

    def security_menu(self):
        run_menu(
            "Login security",
            [
                ("List locked accounts", self.locked_accounts),
                ("Unlock an account", self.unlock_account),
            ],
        )

    def locked_accounts(self):
        now = datetime.now(timezone.utc).isoformat()
        out("Accounts lock for 15 minutes after 5 failed logins.")
        locked = self.users.list_locked_users(now)
        table(self._public_user_rows(locked), USER_COLUMNS)

    def unlock_account(self):
        user = self._pick_user()
        self.users.unlock_user(user.user_id, performed_by=self.actor_id)
        out(f"  {user.username} is unlocked.")

    # ---- Roles and permissions -----------------------------------------

    def roles_menu(self):
        run_menu(
            "Roles and permissions",
            [
                ("View roles and permissions", self.view_roles),
                ("Change a role's permissions", self.update_permissions),
            ],
        )

    def view_roles(self):
        table(
            admin.get_all_roles(),
            [("role_id", "Role"), ("permissions", "Permissions")],
            max_width=90,
        )

    def update_permissions(self):
        role = ask_choice("Role", ROLES)
        current = admin.get_role_permissions(role)["permissions"]
        out(f"Current: {', '.join(current)}")
        permissions = ask_list("New permission list", required=True)
        data = PermissionUpdate(permissions=permissions)
        updated = admin.update_role_permissions(
            role,
            data.permissions,
            performed_by=self.actor_id,
        )
        out(f"  {role} now has: {', '.join(updated['permissions'])}")

    # ---- Reference data ------------------------------------------------

    def reference_menu(self):
        run_menu(
            "Reference data",
            [
                ("List asset categories", self.list_categories),
                ("Add an asset category", self.add_category),
                ("Update an asset category", self.update_category),
                ("List asset statuses", self.list_statuses),
            ],
        )

    def list_categories(self):
        columns = [
            ("category_id", "ID"),
            ("name", "Name"),
            ("code", "Code"),
            ("is_active", "Active"),
            ("description", "Description"),
        ]
        table(admin.get_asset_categories(), columns)

    def add_category(self):
        data = AssetCategoryCreate(
            name=ask("Name"),
            code=ask("Code (letters, numbers, - or _)"),
            description=ask("Description", required=False),
        )
        created = admin.create_asset_category(
            data.name,
            data.code,
            data.description,
            performed_by=self.actor_id,
        )
        out(f"  Added category {created['category_id']}: {created['name']} ({created['code']}).")

    def update_category(self):
        """Update fields on an existing asset category; blank inputs stay unchanged."""
        category_id = ask_int("Category ID", minimum=1)
        out("Press Enter to leave a field unchanged.")

        changes = {}
        name = ask("New name", required=False)
        description = ask("New description", required=False)
        status = ask_choice("Status (Enter to keep)", ["Active", "Inactive"], required=False)

        if name:
            changes["name"] = name
        if description:
            changes["description"] = description
        if status:
            changes["is_active"] = status == "Active"

        if not changes:
            raise ValueError("Nothing to change.")

        data = AssetCategoryUpdate(**changes)
        updated = admin.update_asset_category(
            category_id,
            data.model_dump(exclude_unset=True),
            performed_by=self.actor_id,
        )
        out(
            f"  Saved category {updated['category_id']}: "
            f"{updated['name']} (active: {updated['is_active']})."
        )

    def list_statuses(self):
        table(admin.get_asset_statuses(), [("value", "Status")])

    # ---- Backup and restore --------------------------------------------

    def backup_menu(self):
        run_menu(
            "Backup and restore",
            [
                ("Create a backup", self.create_backup),
                ("List backups", self.list_backups),
                ("Restore from a backup", self.restore_backup),
            ],
        )

    def create_backup(self):
        """Back up system data (#27)."""
        backup = admin.create_backup(self.users.repository, performed_by=self.actor_id)
        out(
            f"  Backup {backup['backup_id']} created "
            f"({backup['user_count']} users, checksum {backup['checksum'][:12]}…)."
        )

    def list_backups(self):
        table(
            admin.list_backups(),
            [
                ("backup_id", "Backup ID"),
                ("created_at", "Created"),
                ("created_by", "By"),
                ("user_count", "Users"),
            ],
            max_width=40,
        )

    def restore_backup(self):
        """Restore system data from a backup (#28). RESTORE must be typed in full
        because restoring replaces all current data.
        """
        backups = admin.list_backups()
        table(
            backups,
            [("backup_id", "Backup ID"), ("created_at", "Created")],
            max_width=40,
            numbered=True,
        )
        if not backups:
            return

        choice = ask_int("Backup number to restore", minimum=1)
        if choice > len(backups):
            raise ValueError(f"Choose a number from 1 to {len(backups)}.")
        backup_id = backups[choice - 1]["backup_id"]

        out("  Restoring replaces ALL current data. A safety backup is taken first.")
        if ask("Type RESTORE to confirm") != "RESTORE":
            raise Back()

        result = admin.restore_backup(
            backup_id,
            self.users.repository,
            performed_by=self.actor_id,
        )
        out(f"  Restored {backup_id}. Safety backup: {result.get('safety_backup_id', '-')}")
