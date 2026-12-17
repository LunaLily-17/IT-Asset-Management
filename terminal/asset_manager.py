"""Asset registration and inventory discovery for the Asset Manager."""
from typing import get_args

from pydantic import TypeAdapter

from models.asset_search import InventoryAssetResponse
from models.asset_request import (
    HARDWARE_TYPES, SOFTWARE_TYPES, HardwareRegistrationRequest, SoftwareRegistrationRequest,
)
from services import asset_service

from .ui import ask, ask_choice, ask_date, ask_float, ask_int, details, out, run_menu, table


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
        ], top_level=True)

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
