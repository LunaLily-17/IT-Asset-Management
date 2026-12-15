"""Asset registration for the Asset Manager."""
from typing import get_args

from models.asset_request import (
    HARDWARE_TYPES, SOFTWARE_TYPES, HardwareRegistrationRequest, SoftwareRegistrationRequest,
)
from services import asset_service

from .ui import ask, ask_choice, ask_date, ask_float, out, run_menu


class AssetManagerMenu:
    def __init__(self, session, users):
        self.session = session
        self.actor_id = session["user_id"]

    def run(self):
        run_menu(f"Asset Manager - {self.session['full_name']}", [
            ("Register a hardware asset", self.register_hardware),
            ("Register a software asset", self.register_software),
        ], top_level=True)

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
