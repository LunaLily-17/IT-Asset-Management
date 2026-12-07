"""Login loop and role dispatch for the terminal app.

Story #25 fills in the real login screen. Until then this module can load the
database and hand a session to the System Administrator menu.
"""
import sys

from database.db_json import load_db
from database.user_repository import UserRepository
from services.system_admin_service import seed_reference_data
from services.user_service import UserService
from terminal.admin import AdminMenu
from terminal.ui import ExitApp, Logout, out, raw

BANNER = "IT Asset Management System"
EXIT_WORDS = {"x", "exit", "q", "quit"}
MENUS = {"System Administrator": AdminMenu}


def build_user_service() -> UserService:
    from services import audit_service
    return UserService(UserRepository(), audit_logger=audit_service.record_event)


def login(users: UserService) -> dict:
    """Placeholder until story #25. Type a seeded username (no password yet)."""
    while True:
        out()
        username = raw("Username: ")
        if username.lower() in EXIT_WORDS:
            raise ExitApp()
        if not username:
            out("  Please enter your username (or x to exit).")
            continue
        user = users.get_by_username(username)
        if user is None or not user.active:
            out("  Invalid username or password.")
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
