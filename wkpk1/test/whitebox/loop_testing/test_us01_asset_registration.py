from unittest.mock import patch
from uuid import UUID
from wkpk1.test.registration import HW, SW, Registration, db_json, service
from models.asset_request import (
    HardwareRegistrationRequest,
    SoftwareRegistrationRequest,
)


class Loops(Registration):
    """#2 Inventory scan and collision retry. Count visits at the collection boundary."""


class Inventory(dict):
    def values(self):
        for entry in super().values():
            self.visits += 1
            yield entry


def scan(kind, size, hit):
    def test(self):
        cls, data = (
            (HardwareRegistrationRequest, HW)
            if kind == "hardware"
            else (SoftwareRegistrationRequest, SW)
        )
        key = "serial_number" if kind == "hardware" else "installation_id"
        entries = Inventory({str(i): {key: str(i)} for i in range(size)})
        entries.visits = 0
        db_json.DB[kind + "_assets"] = entries
        request = cls(**dict(data, **{key: str(hit)}))
        if hit < size:
            with self.assertRaises(service.DuplicateAssetIdentifierError):
                service.register_asset(request)
            self.assertFalse(db_json.DB["audit_logs"])
        else:
            self.assertEqual(service.register_asset(request)[key], str(hit))
        self.actual = entries.visits
        self.assertEqual(entries.visits, min(size, hit + 1))
        self.assertEqual(len(entries), size + int(hit >= size))

    return test


for kind in ("hardware", "software"):
    for size, hit in ((0, 0), (1, 1), (2, 2), (5, 5), (5, 0), (5, 2), (5, 4)):
        case = scan(kind, size, hit)
        case.__name__ = f"test_{kind}_{size}_hit_{hit}"
        case.precondition = f"{size} inventory records"
        case.inputs = dict(size=size, candidate=hit)
        case.expected = min(size, hit + 1)
        case.case_id = f"US01-L-{kind}-{size}-{hit}"
        case.__doc__ = f"{case.case_id} #2 loop register_{kind} • inventory 0..{size-1}, key {hit}, expect {case.expected} visits"
        setattr(Loops, case.__name__, case)


class Retry(Registration):
    def test_l_015_repeated_collision(self):
        """US01-L-015 #2 loop _generate_asset_id • two occupied candidates require three draws."""
        values = [UUID(hex=c * 32) for c in "abc"]
        with patch.object(service, "uuid4", side_effect=values) as draw:
            result = service._generate_asset_id(
                "HW", {"HW-" + "A" * 12, "HW-" + "B" * 12}
            )
        self.assertEqual(result, "HW-" + "C" * 12)
        self.assertEqual(draw.call_count, 3)


from wkpk1.test.registration_flows import Flow, answers


class MenuLoops(Flow):
    def test_l_016_repeat_after_rejection(self):
        """US01-L-016 #2 loop run • zero actions on logout, then cancel, two rejected and two accepted actions before logout."""
        self.start()
        self.terminal()
        self.assertEqual(self.menu_visits, 1)
        laptop = dict(HW, purchase_date="2024-01-01", warranty_expiry="2026-01-01")
        invalid = dict(HW, serial_number="")
        output = self.terminal(
            "1",
            "b",
            *answers(invalid),
            *answers(laptop),
            *answers(laptop),
            *answers(SW),
        )
        self.assertEqual(self.menu_visits, 6)
        self.assertEqual(output.count("Cancelled."), 1)
        self.assertEqual(output.count("Error:"), 2)
        self.route(SW, conflict=True)
        self.inventory([laptop, SW])

    def test_l_017_collection_scan(self):
        """US01-L-017 #2 loop load_db • invalid first or last collection stops validation at that collection."""
        import json
        from database import db_json

        self.trace = []
        for index in (0, len(db_json.COLLECTIONS) - 1):
            name = db_json.COLLECTIONS[index]
            db_json.DB_FILE_PATH.write_text(json.dumps({name: []}))
            with self.assertRaisesRegex(ValueError, name) as error:
                db_json.load_db()
            self.trace.append(dict(position=index, error=str(error.exception)))
