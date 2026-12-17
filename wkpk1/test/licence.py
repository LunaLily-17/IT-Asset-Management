from datetime import date

from database import db_json
from models.asset_lifecycle_schema import LicenceCreateRequest
from services import asset_lifecycle_service as life
from wkpk1.test.registration import Registration, SW, SoftwareRegistrationRequest, service

TODAY = date(2025, 3, 1)
TYPES = ("Per Device", "Per User", "Site", "Subscription")
FIELDS = dict(vendor="Vendor", product="Editor", licence_type="Per Device", entitlements=5)


class Licences(Registration):
    def add(self, **fields):
        request = LicenceCreateRequest(**(FIELDS | fields))
        return life.create_licence(request, "42")

    def install(self, **fields):
        index = len(db_json.DB["software_assets"])
        data = SW | {"installation_id": f"APP-{index}"} | fields
        return service.register_asset(SoftwareRegistrationRequest(**data), "42")["asset_id"]

    def assess(self, record):
        return life.run_compliance_check(record["licence_id"], "43", TODAY)
