"""Seed script to populate starter data for CLI.

Usage:
    python -m database.seed            
    python -m database.seed --reset    

"""

import argparse
import os
from datetime import date

from database import db_json
from database.memory import EMPLOYEES
from database.user_repository import UserRepository, default_users_file
from models.asset_lifecycle_schema import (
    AssetDisposalRequest, LicenceCreateRequest, MaintenanceCreateRequest,
)
from models.asset_request import (
    AssetAssignmentRequest, HardwareRegistrationRequest, SoftwareRegistrationRequest,
)
from services import asset_lifecycle_service as lifecycle
from services import asset_service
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


def seed(password: str, *, include_assets: bool = False) -> None:
    """Seed accounts and reference data, optionally including the CLI inventory."""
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

    if include_assets:
        _seed_asset_manager_data()


def _seed_asset_manager_data() -> None:
    today = date.today()

    def hardware(serial, title, kind, model, location):
        request = HardwareRegistrationRequest(
            category="Hardware", asset_type=kind, title=title, location=location,
            manufacturer="Alder Systems", model=model, serial_number=serial,
        )
        try:
            return asset_service.register_hardware(request, "seed")["asset_id"]
        except asset_service.DuplicateAssetIdentifierError:
            # Never replay lifecycle actions on an existing asset.
            return None

    hardware("AM-001", "Loan laptop", "Laptop", "Leaf 14", "IT stores")
    hardware("AM-002", "Lab workstation", "Desktop", "Tower 6", "Lab 2")
    printer = hardware("AM-003", "Colour printer", "Printer", "Ink 40", "Library")
    if printer:
        lifecycle.add_maintenance(printer, MaintenanceCreateRequest(
            maintenance_type="Inspection", description="Checked paper feed and print quality",
            status="Completed", start_date=today, completion_date=today,
        ), "seed")

    for employee_id, serial, title, kind, model, location in (
        ("E001", "AM-004", "Staff laptop", "Laptop", "Leaf 15", "North office"),
        ("E001", "AM-005", "Backup drive", "Storage Device", "Vault 2", "North office"),
        ("E002", "AM-006", "Finance workstation", "Desktop", "Tower 8", "Finance"),
    ):
        if db_json.DB["employees"][employee_id].get("status") != "Active":
            continue
        asset_id = hardware(serial, title, kind, model, location)
        if asset_id:
            asset_service.assign_asset(asset_id, AssetAssignmentRequest(
                employee_id=employee_id, condition_at_handover="Good",
            ), "seed")

    laptop = hardware("AM-007", "Teaching laptop", "Laptop", "Leaf 13", "IT workshop")
    if laptop:
        lifecycle.add_maintenance(laptop, MaintenanceCreateRequest(
            maintenance_type="Repair", description="Replace cracked display",
            status="In Progress", start_date=today,
        ), "seed")

    server = hardware("AM-008", "Legacy server", "Server", "Rack 1", "IT stores")
    if server:
        lifecycle.retire_or_dispose(server, AssetDisposalRequest(
            action="Retire", effective_date=today, reason="Vendor support ended",
        ), "seed")

    _seed_software("Draftworks", "DW", 2)
    _seed_software("Chartbench", "CB", 1)


def _seed_software(product: str, code: str, seats: int) -> None:
    vendor = "Fenmere Software"
    # Compliance groups installations and licences by vendor and product.
    software = asset_service.list_assets("Software")
    for record in lifecycle.list_licences() + software:
        if (record["vendor"].casefold() == vendor.casefold()
                and record["product"].casefold() == product.casefold()):
            return

    installations = [
        SoftwareRegistrationRequest(
            category="Software", asset_type="Application", title=f"{product} (Lab {room})",
            vendor=vendor, product=product, version="3.1", location=f"Lab {room}",
            installation_id=f"AM-{code}-{room}",
        )
        for room in (1, 2)
    ]
    existing = {a["installation_id"].strip().casefold() for a in software}
    if any(item.installation_id.casefold() in existing for item in installations):
        return

    for item in installations:
        asset_service.register_software(item, "seed")
    licence = lifecycle.create_licence(LicenceCreateRequest(
        vendor=vendor, product=product, licence_type="Per Device", entitlements=seats,
    ), "seed")
    lifecycle.run_compliance_check(licence["licence_id"], "seed")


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
    seed(seed_password, include_assets=True)

    print(f"Seeded data in {db_json.DB_FILE_PATH.parent}")
    print("Demo accounts:")
    for username, _, _, role, employee_id in DEMO_USERS:
        badge = f" ({employee_id})" if employee_id else ""
        print(f"  {username:<9} {role}{badge}")


if __name__ == "__main__":
    main()