"""Load demo System Administrator data so the API and terminal can be tried.

    python -m database.seed            # only fills an empty database
    python -m database.seed --reset    # wipes runtime data first

Demo logins all use the password in ITAM_SEED_PASSWORD (default: Passw0rd!23)
The same password is given to every demo account.
"""
import argparse
import os

from database import db_json
from database.user_repository import UserRepository, default_users_file
from services.system_admin_service import seed_reference_data
from services.user_service import UserService

DEMO_USERS = [
    # username, full name, email, role, employee_id
    ("tino", "Tino Joseph", "tino@example.com", "System Administrator", None),
    ("win", "Kyi Phyu Win", "win@example.com", "Asset Manager", None),
    ("franklin", "Franklin Nosike", "franklin@example.com", "Employee", "E001"),
    ("alex", "Alex Morgan", "alex@example.com", "Employee", "E002"),
    ("rohit", "Rohit", "rohit@example.com", "Auditor", None),
]


def reset() -> None:
    """Delete the runtime JSON files so the next seed starts from nothing."""
    for path in (db_json.DB_FILE_PATH, default_users_file()):
        if os.path.exists(path):
            os.remove(path)


def seed(password: str) -> None:
    """Fill the database with demo users and reference data. Safe to run twice."""
    db_json.load_db()
    seed_reference_data()
    users = UserService(UserRepository())
    _seed_users(users, password)


def _seed_users(users: UserService, password: str) -> None:
    """One login per role, created through UserService."""
    if users.list_users():
        return
    for username, full_name, email, role, employee_id in DEMO_USERS:
        users.create_user(username, full_name, email, role, password=password,
                          employee_id=employee_id, performed_by="seed")


def main() -> None:
    """Command-line entry point: `python -m database.seed [--reset]`."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--reset", action="store_true", help="delete existing runtime data first")
    args = parser.parse_args()
    if args.reset:
        reset()
    password = os.getenv("ITAM_SEED_PASSWORD", "Passw0rd!23")
    seed(password)
    print(f"Seeded data in {db_json.DB_FILE_PATH.parent}")
    print("Demo accounts:")
    for username, _, _, role, employee_id in DEMO_USERS:
        print(f"  {username:<9} {role}" + (f" ({employee_id})" if employee_id else ""))


if __name__ == "__main__":
    main()
