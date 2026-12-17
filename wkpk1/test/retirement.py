from models.asset_lifecycle_schema import AssetDisposalRequest
from services import asset_lifecycle_service as life
from wkpk1.test.registration import HW, HardwareRegistrationRequest, Registration, service

DISPOSAL = dict(approval_reference="A1", disposal_method="Recycled", evidence_references=["C1"])


def request(action="Retire", **fields):
    values = dict(action=action, effective_date="2024-02-29", reason="Obsolete")
    return AssetDisposalRequest(**(values | fields))


class Retirement(Registration):
    def setUp(self):
        super().setUp()
        self.key = service.register_asset(HardwareRegistrationRequest(**HW), "2")["asset_id"]

    def record(self, **fields):
        return life.retire_or_dispose(self.key, request(**fields), "42")
