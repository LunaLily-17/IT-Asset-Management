"""Login screen and role routing for the terminal application."""
import sys

from database.db_json import load_db
from database.user_repository import UserRepository
from services import audit_service
from services.auth_service import AccountLocked, AuthenticationError, authenticate
from services.system_admin_service import seed_reference_data
from services.user_service import UserService

from .admin import AdminMenu
from .asset_manager import AssetManagerMenu
from .auditor import AuditorMenu
from .ui import EXIT_WORDS, ExitApp, Logout, out, raw

MENUS = {
    "System Administrator": AdminMenu,
    "Asset Manager": AssetManagerMenu,
    "Auditor": AuditorMenu,
}

BANNER = r"""
==============================================
   IT Asset Management System - Terminal
==============================================
Type x at the login prompt to exit. In menus, 0 goes back or logs out.
At any question, type b to cancel and go back.
"""


def build_user_service() -> UserService:
    """Wire UserService with the audit logger so logins are recorded."""
    return UserService(UserRepository(), audit_logger=audit_service.record_event)


def login(users: UserService) -> dict:
    """Ask for credentials until a login succeeds; uses the same lockout rules as the service."""
    while True:
        out()
        username = raw("Username: ")
        if username.lower() in EXIT_WORDS:
            raise ExitApp()
        if not username:
            out("  Please enter your username (or x to exit).")
            continue
        password = raw("Password: ", secret=True)
        try:
            user, _token, _ttl = authenticate(users, username, password)
        except AccountLocked as exc:
            out(f"  {exc}")
            continue
        except AuthenticationError as exc:
            out(f"  {exc}.")
            continue
        return {"user_id": str(user.user_id), "username": user.username, "full_name": user.full_name,
                "role": user.role, "employee_id": user.employee_id}


def run_session(session: dict, users: UserService) -> None:
    """Open the menu for the user's role and stay there until they log out."""
    out(f"\nWelcome, {session['full_name']}. You are logged in as {session['role']}.")
    menu = MENUS.get(session["role"])
    if menu is None:
        out(f"  The role '{session['role']}' has no terminal menu in this System Administrator patch set.")
        return
    try:
        menu(session, users).run()
    except Logout:
        pass
    out(f"Logged out {session['username']}.")


def main(argv=None) -> int:
    """Entry point for `python cli.py`. Returns the process exit code (1 if there is no data yet).
    """
    load_db()
    seed_reference_data()
    users = build_user_service()
    out(BANNER)
    if not users.list_users():
        out("There are no user accounts yet. Load the demo data first:\n"
            "    python -m database.seed --reset")
        return 1
    try:
        while True:  # login -> menu -> logout, until the user exits
            run_session(login(users), users)
    except (ExitApp, KeyboardInterrupt):
        out("\nGoodbye.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
