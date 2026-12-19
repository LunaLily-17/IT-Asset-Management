"""Seed script to populate starter data for CLI.

Usage:
    python -m database.seed            
    python -m database.seed --reset    

"""

import argparse
import os

from database import db_json
from database.memory import EMPLOYEES
from database.user_repository import UserRepository, default_users_file
from services.system_admin_service import seed_reference_data
from services.user_service import UserService

# Sample accounts covering each roles
DEMO_USERS = [
    # username, full name, email, role, employee_id
    ("tino", "Tino Joseph", "tino@example.com", "System Administrator", None),
    ("win", "Kyi Phyu Win", "win@example.com", "Asset Manager", None),
    ("franklin", "Franklin Nosike", "franklin@example.com", "Employee", "E001"),
    ("alex", "Alex Morgan", "alex@example.com", "Employee", "E002"),
    ("rohit", "Rohit", "rohit@example.com", "Auditor", None),
]


def reset() -> None:
    """Remove existing runtime JSON files so seeding starts with a clean slate."""
    for file_path in (db_json.DB_FILE_PATH, default_users_file()):
        if os.path.exists(file_path):
            os.remove(file_path)


def seed(password: str) -> None:
    """Populate reference data and demo users. Safe to re-run without duplicates."""
    db_json.load_db()
    seed_reference_data()
    users = UserService(UserRepository())
    _seed_users(users, password)
    # Allocation validates against persisted employees, including existing inactive records.
    with db_json.transaction() as db:
        for employee in EMPLOYEES:
            db["employees"].setdefault(employee.employee_id, {
                "employee_id": employee.employee_id,
                "full_name": employee.full_name,
                "department": employee.department,
                "status": "Active" if employee.is_active else "Inactive",
            })


def _seed_users(users: UserService, password: str) -> None:
    """Create one demo account per role if the user store is currently empty."""
    if users.list_users():
        return

    for username, full_name, email, role, employee_id in DEMO_USERS:
        users.create_user(
            username,
            full_name,
            email,
            role,
            password=password,
            employee_id=employee_id,
            performed_by="seed",
        )


def main() -> None:
    """CLI entry point for `python -m database.seed [--reset]`."""
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="delete existing runtime data files before seeding",
    )
    args = parser.parse_args()

    if args.reset:
        reset()

    seed_password = os.getenv("ITAM_SEED_PASSWORD", "Passw0rd!23")
    seed(seed_password)

    print(f"Seeded data in {db_json.DB_FILE_PATH.parent}")
    print("Demo accounts:")
    for username, _, _, role, employee_id in DEMO_USERS:
        badge = f" ({employee_id})" if employee_id else ""
        print(f"  {username:<9} {role}{badge}")


if __name__ == "__main__":
    main()