from wkpk1.test.registration import HW, INVALID, OK, VM, Registration, rows


class MutationOracles(Registration):
    """Manual specification oracles for conditional replacements. Separate from generated mutants."""


rows(
    MutationOracles,
    "M",
    [
        ("require_both_physical_details", dict(HW, model=None), INVALID, None),
        ("virtual_exemption", VM, OK, None),
        (
            "alternate_alone",
            dict(HW, serial_number=None, unique_identifier="A"),
            OK,
            None,
        ),
        ("inclusive_zero", dict(HW, cost=0), OK, None),
    ],
)

from wkpk1.test.registration_flows import Flow, answers
from wkpk1.test.registration import SW, db_json


class PersistenceMutants(Flow):
    def test_m_005_ownership_and_uniqueness(self):
        """US01-M-005 #2 mutation run • detect lost actor, inverted match and wrong installation key with dated two-channel registration."""
        self.start()
        first = dict(HW, warranty_expiry="2026-12-31", purchase_date="2024-12-31")
        prior = self.route(VM)
        self.assertEqual(
            self.terminal(*answers(first), *answers(SW)).count("Registered "), 2
        )
        self.route(dict(SW, installation_id="app1"), conflict=True)
        self.route(dict(VM, unique_identifier="sn1"), conflict=True)
        self.inventory([first, SW, VM])
        for event in db_json.DB["audit_logs"].values():
            self.assertEqual(
                event["performed_by"],
                None if event["asset_id"] == prior["asset_id"] else "42",
            )
            self.assertEqual(event["event_type"], "ASSET_REGISTERED")

    def test_m_006_missing_identifiers(self):
        """US01-M-006 #2 mutation validate_hardware • false/false must reject even when both physical details are present."""
        self.check_registration(dict(HW, serial_number=None), INVALID)
