from itertools import product
from wkpk1.test.registration import HW, INVALID, OK, Registration, rows


class Conditions(Registration):
    """#2 Cross the two identifier conditions with type and physical details."""


def combinations():
    for bits in product((False, True), repeat=5):
        serial, alternate, physical, maker, model = bits
        data = dict(
            HW,
            asset_type="Laptop" if physical else "Virtual Machine",
            serial_number="S" if serial else None,
            unique_identifier="U" if alternate else None,
            manufacturer="M" if maker else None,
            model="X" if model else None,
        )
        accepted = any((serial, alternate)) and (not physical or all((maker, model)))
        yield "truth_" + "".join(str(int(b)) for b in bits), data, (
            OK if accepted else INVALID
        ), None


rows(Conditions, "CT", combinations())

from wkpk1.test.registration_flows import Flow, answers
from wkpk1.test.registration import SW, service, db_json


class Dispatch(Flow):
    def test_ct_033_type_and_identifier_decisions(self):
        """US01-CT-033 #2 conditions register_asset • HW, SW and neither, both outcomes of normalized identifier matches and date presence."""
        self.start()
        with self.assertRaises(TypeError):
            service.register_asset(object())
        self.assertFalse(any(db_json.DB.values()))
        first = dict(HW, unique_identifier="A", warranty_expiry="2027-09-01")
        second = dict(HW, serial_number="S2", purchase_date="2026-01-01")
        self.route(first)
        self.assertEqual(
            self.terminal(*answers(second), *answers(SW)).count("Registered "), 2
        )
        for data in (
            dict(HW, serial_number="a"),
            dict(HW, unique_identifier="s2", serial_number="new"),
            SW,
        ):
            self.route(data, conflict=True)
        self.inventory([first, second, SW])

    def test_ct_034_storage_predicates(self):
        """US01-CT-034 #2 conditions load_db • wrong root skips collection guard, object with invalid collection reaches it."""
        self.trace = []
        for raw, word in (
            ("[]", "root"),
            ('{"hardware_assets":null}', "hardware_assets"),
        ):
            db_json.DB_FILE_PATH.write_text(raw)
            with self.assertRaisesRegex(ValueError, word) as caught:
                db_json.load_db()
            self.trace.append(dict(raw=raw, message=str(caught.exception)))
