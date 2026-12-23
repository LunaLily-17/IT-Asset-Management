"""Asset registration and inventory discovery for the Asset Manager."""
from typing import get_args

from pydantic import TypeAdapter

from database import db_json
from models.asset_lifecycle_schema import (
    LicenceCreateRequest, LicenceType, MaintenanceCreateRequest, MaintenanceStatus, MaintenanceType, MaintenanceUpdateRequest,
    AssetDisposalRequest, AssetReturnRequest, AssetTransferRequest, DisposalMethod, ReturnCondition,
)
from models.asset_search import InventoryAssetResponse
from models.asset_request import (
    HARDWARE_TYPES, SOFTWARE_TYPES, AssetAssignmentRequest, HardwareRegistrationRequest, SoftwareRegistrationRequest,
)
from services import asset_lifecycle_service as lifecycle
from services import asset_service
from services import employee_service

from .ui import (
    CANCEL_WORDS, Back, ask, ask_choice, ask_date, ask_float, ask_int, ask_list, ask_yes_no,
    details, out, raw, run_menu, table,
)


ASSET_COLUMNS = [
    ("asset_id", "Asset ID"), ("title", "Title"), ("category", "Category"),
    ("asset_type", "Type"), ("status", "Status"), ("location", "Location"),
]
INVENTORY = TypeAdapter(InventoryAssetResponse)


def all_assets():
    """Return a sorted inventory snapshot without a page-size cap."""
    records = asset_service.list_assets()
    records.sort(key=lambda item: item["asset_id"])
    return [INVENTORY.validate_python(item).model_dump() for item in records]


def page_size(value):
    size = int(value)
    if not 1 <= size <= 100:
        raise ValueError("Page size must be between 1 and 100.")
    return size


def pick_asset(prompt="Asset", assets=None):
    """Show a numbered list and accept either the row number or the asset ID."""
    assets = all_assets() if assets is None else assets
    table(assets, ASSET_COLUMNS[:5], numbered=True)
    if not assets:
        raise LookupError("There are no assets to choose from.")

    def resolve(value):
        if value.isdigit() and 1 <= int(value) <= len(assets):
            return assets[int(value) - 1]["asset_id"]
        for asset in assets:
            if asset["asset_id"].casefold() == value.casefold():
                return asset["asset_id"]
        raise ValueError(f"Enter a row number (1-{len(assets)}) or an asset ID from the list.")

    return ask(f"{prompt} (row number or asset ID)", validate=resolve)


def pick_employee(prompt="Employee ID"):
    with db_json.DB_LOCK:
        employees = [dict(row, employee_id=key) for key, row in db_json.DB["employees"].items()]
    if not employees:
        raise LookupError("There are no employees to choose from.")
    table(employees, [("employee_id", "ID"), ("full_name", "Name"),
                      ("department", "Dept"), ("status", "Status")])
    return ask(prompt).upper()


class AssetManagerMenu:
    def __init__(self, session, users):
        self.session = session
        self.actor_id = session["user_id"]

    def run(self):
        run_menu(f"Asset Manager - {self.session['full_name']}", [
            ("Register a hardware asset", self.register_hardware),
            ("Register a software asset", self.register_software),
            ("List all assets", self.list_assets),
            ("Search and filter assets", self.search_assets),
            ("View asset details", self.view_asset),
            ("Asset assignments", self.assignment_menu),
            ("Retire or dispose of an asset", self.retire),
            ("Retirement and disposal history", self.disposal_records),
            ("Update asset details", self.update_asset),
            ("Maintenance and repairs", self.maintenance_menu),
            ("Software licences", self.licence_menu),
            ("Asset lifecycle management", self.lifecycle_menu),
            ("Review employee requests", self.review_employee_requests),
        ], top_level=True)

    def assignment_menu(self):
        run_menu("Assignments", [
            ("Assign an asset to an employee", self.assign),
            ("View an asset's current assignment", self.current_assignment),
            ("Record a return", self.record_return),
            ("Transfer to another employee", self.transfer),
        ])

    def assign(self):
        available = [a for a in all_assets() if a["status"] == "Available"]
        asset_id = pick_asset("Asset to assign", available)
        employee_id = pick_employee()
        request = AssetAssignmentRequest(
            employee_id=employee_id,
            assignment_date=ask_date("Assignment date", required=False),
            due_date=ask_date("Return due date", required=False),
            condition_at_handover=ask("Condition at handover", required=False),
            notes=ask("Notes", required=False),
        )
        assignment = asset_service.assign_asset(asset_id=asset_id, request=request, assigned_by=self.actor_id)
        out(f"  Assigned {asset_id} to {employee_id} (assignment {assignment['assignment_id']}).")

    def current_assignment(self):
        details(asset_service.get_current_asset_assignment(pick_asset()))

    def record_return(self):
        """Record a return (#6). The condition decides whether it goes back to Available or to
        maintenance.
        """
        assigned = [a for a in all_assets() if a["status"] == "Assigned"]
        asset_id = pick_asset("Asset being returned", assigned)
        request = AssetReturnRequest(return_date=ask_date("Return date", default="today"),
                                     condition_on_return=ask_choice("Condition", list(get_args(ReturnCondition))),
                                     notes=ask("Notes", required=False))
        closed = lifecycle.record_return(asset_id, request.return_date, request.condition_on_return,
                                         request.notes, self.actor_id)
        asset = asset_service.get_asset(asset_id)
        out(f"  Return recorded for {asset_id} (assignment {closed['assignment_id']}). "
            f"Asset status is now {asset['status']}.")

    def transfer(self):
        """Move an assigned asset straight to another employee (#6) without a separate return."""
        assigned = [a for a in all_assets() if a["status"] == "Assigned"]
        asset_id = pick_asset("Asset to transfer", assigned)
        to_employee = pick_employee("Transfer to employee ID")
        request = AssetTransferRequest(to_employee_id=to_employee,
                                       transfer_date=ask_date("Transfer date", default="today"),
                                       due_date=ask_date("New return due date", required=False),
                                       condition_at_handover=ask("Condition at handover", required=False),
                                       notes=ask("Notes", required=False))
        result = lifecycle.transfer_asset(asset_id, request, self.actor_id)
        out(f"  Transferred {asset_id} from {result['closed_assignment']['employee_id']} to "
            f"{result['new_assignment']['employee_id']}.")

    def list_assets(self):
        table(all_assets(), ASSET_COLUMNS)

    def search_assets(self):
        out("Leave filters blank to skip them. All supplied filters must match.")
        found, total = asset_service.search_assets(
            asset_id=ask("Exact asset ID (case-sensitive)", required=False),
            category=ask_choice("Category", ["Hardware", "Software"], required=False),
            status=ask("Exact status (ignores case)", required=False),
            location=ask("Location contains", required=False),
            manufacturer=ask("Manufacturer contains (hardware)", required=False),
            model=ask("Model contains (hardware)", required=False),
            search=ask("Search text or identifier", required=False),
            limit=ask("Page size (1-100)", default="50", validate=page_size),
            offset=ask_int("Offset", minimum=0, default="0"),
        )
        if total and not found:
            out("No assets on this page. Try offset 0 to see the first page.")
        else:
            table(found, ASSET_COLUMNS)
        out(f"Showing {len(found)} of {total} matching assets.")

    def view_asset(self):
        asset_id = ask("Asset ID").upper()
        record = asset_service.get_asset(asset_id)
        if record is None:
            raise LookupError(f"Asset not found: {asset_id}")
        details(INVENTORY.validate_python(record).model_dump(), title="Asset details")

    def _common_fields(self):
        """Questions shared by hardware and software registration."""
        return dict(title=ask("Title"), location=ask("Location"),
                    purchase_date=ask_date("Purchase date", required=False),
                    supplier=ask("Supplier", required=False), cost=ask_float("Cost (GBP)"))

    def register_hardware(self):
        asset_type = ask_choice("Hardware type", list(get_args(HARDWARE_TYPES)))
        fields = self._common_fields()
        fields.update(manufacturer=ask("Manufacturer", required=asset_type != "Virtual Machine"),
                      model=ask("Model", required=asset_type != "Virtual Machine"),
                      serial_number=ask("Serial number", required=False),
                      unique_identifier=ask("Other unique identifier (if no serial)", required=False),
                      warranty_expiry=ask_date("Warranty expiry", required=False))
        request = HardwareRegistrationRequest(category="Hardware", asset_type=asset_type, **fields)
        asset = asset_service.register_asset(request, performed_by=self.actor_id)
        out(f"  Registered {asset['asset_id']}: {asset['title']} ({asset['status']}).")

    def register_software(self):
        asset_type = ask_choice("Software type", list(get_args(SOFTWARE_TYPES)))
        fields = self._common_fields()
        fields.update(vendor=ask("Vendor"), product=ask("Product"), version=ask("Version"),
                      installation_id=ask("Installation ID"))
        request = SoftwareRegistrationRequest(category="Software", asset_type=asset_type, **fields)
        asset = asset_service.register_asset(request, performed_by=self.actor_id)
        out(f"  Registered {asset['asset_id']}: {asset['title']} ({asset['status']}).")

    def retire(self):
        """Retire or dispose of an asset (#3). Asks for confirmation because it can't be undone."""
        asset_id = pick_asset()
        action = ask_choice("Action", ["Retire", "Dispose"])
        fields = dict(action=action, effective_date=ask_date("Effective date", default="today"),
                      reason=ask("Reason"))
        if action == "Dispose":
            out("Disposal needs an approval reference, a method and at least one evidence reference.")
            fields.update(approval_reference=ask("Approval reference"),
                          disposal_method=ask_choice("Disposal method", list(get_args(DisposalMethod))),
                          evidence_references=ask_list("Evidence references", required=True))
        else:
            fields["approval_reference"] = ask("Approval reference", required=False)
            fields["evidence_references"] = ask_list("Evidence references")
        fields["notes"] = ask("Notes", required=False)
        if not ask_yes_no(f"{action} {asset_id}? This cannot be undone", default=False):
            out("  Cancelled.")
            return
        record = lifecycle.retire_or_dispose(asset_id, AssetDisposalRequest(**fields), self.actor_id)
        out(f"  {asset_id}: {action.lower()} recorded ({record['retirement_id']}).")

    def disposal_records(self):
        table(lifecycle.get_disposal_records(pick_asset()),
              [("retirement_id", "Record"), ("action", "Action"), ("effective_date", "Effective"),
               ("reason", "Reason"), ("approval_reference", "Approval"), ("disposal_method", "Method")])

    @staticmethod
    def _ask_new_text(asset, fields, changes):
        for key, label in fields:
            value = ask(f"{label} (now: {asset.get(key) or '-'})", required=False)
            if value:
                changes[key] = value

    def update_asset(self):
        """Prompt for partial edits, keeping current values on Enter."""
        asset_id = pick_asset()
        asset = asset_service.get_asset(asset_id)
        out("Type a new value, or press Enter to keep the current one.")
        changes = {}
        self._ask_new_text(asset, [("title", "Title"), ("location", "Location"), ("supplier", "Supplier")], changes)
        purchase = ask_date(f"Purchase date (now: {asset.get('purchase_date') or '-'})", required=False)
        if purchase:
            changes["purchase_date"] = purchase
        current_cost = asset.get("cost")
        cost = ask_float(f"Cost (now: {current_cost if current_cost is not None else '-'})")
        if cost is not None:
            changes["cost"] = cost
        if asset["category"] == "Hardware":
            self._ask_new_text(asset, [("manufacturer", "Manufacturer"), ("model", "Model")], changes)
            warranty = ask_date(f"Warranty expiry (now: {asset.get('warranty_expiry') or '-'})", required=False)
            if warranty:
                changes["warranty_expiry"] = warranty
        else:
            self._ask_new_text(asset, [("version", "Version")], changes)
        updated = lifecycle.update_asset(asset_id, changes, self.actor_id)
        out(f"  Saved {updated['asset_id']}.")

    def maintenance_menu(self):
        run_menu("Maintenance", [
            ("Record maintenance or a repair", self.add_maintenance),
            ("Update a maintenance record", self.update_maintenance),
            ("View maintenance history", self.maintenance_history),
        ])

    def add_maintenance(self):
        asset_id = pick_asset()
        status = ask_choice("Status", [s for s in get_args(MaintenanceStatus) if s != "Cancelled"],
                            default="Scheduled")
        request = MaintenanceCreateRequest(
            maintenance_type=ask_choice("Type", list(get_args(MaintenanceType))),
            description=ask("Description"), status=status,
            start_date=ask_date("Start date", default="today"),
            completion_date=ask_date("Completion date", required=status == "Completed"),
            vendor=ask("Vendor", required=False), cost=ask_float("Cost (GBP)"))
        record = lifecycle.add_maintenance(asset_id, request, self.actor_id)
        out(f"  Maintenance {record['maintenance_id']} recorded ({record['status']}).")

    def _history_columns(self):
        return [("maintenance_id", "ID"), ("maintenance_type", "Type"), ("status", "Status"),
                ("start_date", "Start"), ("completion_date", "Done"), ("description", "Description")]

    def update_maintenance(self):
        """Move a maintenance record to its next status."""
        asset_id = pick_asset()
        records = lifecycle.get_maintenance_history(asset_id)
        table(records, self._history_columns(), numbered=True)
        if not records:
            return
        row = ask_int("Record number", minimum=1)
        if row > len(records):
            raise ValueError(f"Choose a number from 1 to {len(records)}.")
        status = ask_choice("New status", ["In Progress", "Completed", "Cancelled"])
        request = MaintenanceUpdateRequest(status=status,
                                           completion_date=ask_date("Completion date", required=False),
                                           notes=ask("Notes", required=False))
        record = lifecycle.update_maintenance(asset_id, records[row - 1]["maintenance_id"], request, self.actor_id)
        out(f"  Maintenance {record['maintenance_id']} is now {record['status']}.")

    def maintenance_history(self):
        table(lifecycle.get_maintenance_history(pick_asset()), self._history_columns())

    def licence_menu(self):
        run_menu("Software licences", [
            ("Record a software licence", self.add_licence),
            ("List licences", self.list_licences),
            ("Run a compliance check", self.compliance_check),
            ("View a compliance assessment", self.view_assessment),
        ])

    @staticmethod
    def _ask_licence_key():
        key = raw("Licence key (optional): ", secret=True).strip()
        if key.lower() in CANCEL_WORDS:
            raise Back()
        return key or None

    def add_licence(self):
        licence_type = ask_choice("Licence type", list(get_args(LicenceType)))
        request = LicenceCreateRequest(
            vendor=ask("Vendor"), product=ask("Product"), licence_type=licence_type,
            entitlements=ask_int("Number of entitlements", required=licence_type != "Site", minimum=0),
            licence_key=self._ask_licence_key(),
            expiry_date=ask_date("Expiry date", required=False),
            purchase_reference=ask("Purchase reference", required=False))
        licence = lifecycle.create_licence(request, self.actor_id)
        out(f"  Licence {licence['licence_id']} recorded for {licence['vendor']} {licence['product']}.")

    def _licence_columns(self):
        return [("licence_id", "Licence"), ("vendor", "Vendor"), ("product", "Product"),
                ("licence_type", "Type"), ("entitlements", "Seats"), ("expiry_date", "Expires"),
                ("licence_key_masked", "Key")]

    def list_licences(self):
        table(lifecycle.list_licences(), self._licence_columns())

    def compliance_check(self):
        """Run a licence compliance check and show the outcome with its reasons."""
        licences = lifecycle.list_licences()
        table(licences, self._licence_columns(), numbered=True)
        if not licences:
            return
        row = ask_int("Licence number", minimum=1)
        if row > len(licences):
            raise ValueError(f"Choose a number from 1 to {len(licences)}.")
        result = lifecycle.run_compliance_check(licences[row - 1]["licence_id"], self.actor_id)
        details(result, [("assessment_id", "Assessment"), ("outcome", "Outcome"),
                         ("entitlements", "Entitlements"), ("installations", "Installations"),
                         ("installation_asset_ids", "Installed on"), ("rationale", "Why")])

    def view_assessment(self):
        details(lifecycle.get_assessment(ask("Assessment ID (e.g. LCA-...)")))

    def review_employee_requests(self):
        requests = employee_service.list_employee_requests()
        if not requests:
            out("There are no employee requests.")
            return
        table(requests, [("request_id", "Request ID"), ("employee_id", "Employee"),
                         ("request_type", "Type"), ("asset_id", "Asset"),
                         ("status", "Status"), ("submitted_at", "Submitted")])
        request_id = ask("Request ID to review")
        record = next((row for row in requests if row["request_id"] == request_id), None)
        if record is None:
            raise LookupError("Employee request not found")
        details(record, title="Employee request")
        status = ask_choice("Update status", ["In Progress", "Approved", "Rejected", "Completed"])
        notes = ask("Review notes", required=False)
        updated = employee_service.update_employee_request(request_id, status, notes, self.actor_id)
        out(f"Request {updated['request_id']} updated to {updated['status']}.")
        if updated["request_type"] == "Return" and status in {"Approved", "In Progress"}:
            out("Use Asset assignments > Record a return after the asset has physically been handed back.")

    def lifecycle_menu(self):
        run_menu("Asset lifecycle management", [
            ("Change asset status", self.change_status),
            ("View asset status history", self.status_history),
        ])

    def change_status(self):
        asset_id = pick_asset()
        status = ask_choice("New status", ["Available", "Under Maintenance"])
        asset = lifecycle.change_lifecycle_status(asset_id, status, ask("Reason"), self.actor_id)
        out(f"  {asset_id} is now {asset['status']}.")

    def status_history(self):
        table(lifecycle.get_status_history(pick_asset()),
              [("changed_at", "When"), ("previous_status", "From"), ("new_status", "To"),
               ("reason", "Reason"), ("changed_by", "By"), ("source", "Source")])
