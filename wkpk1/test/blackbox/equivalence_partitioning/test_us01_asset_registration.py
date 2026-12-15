from wkpk1.test.registration import DUP, HW, INVALID, OK, SW, VM, Registration, rows


class Partitions(Registration):
    """#2 Valid, omitted, unsupported, blank and occupied partitions."""


def partitions():
    for data in (HW, SW, VM):
        yield "optional_absent", data, OK, None
        for field in data:
            yield "missing_" + field, {
                k: v for k, v in data.items() if k != field
            }, INVALID, None
            yield "blank_" + field, dict(data, **{field: "  "}), INVALID, None
    for field, value in dict(
        category="Media",
        status="Assigned",
        asset_type="Book",
        cost=float("inf"),
        supplier=" ",
        purchase_date="2025-02-29",
        asset_id="HW-1",
        assigned_employee_id="E1",
    ).items():
        yield "invalid_" + field, dict(HW, **{field: value}), INVALID, None
    yield "cross_field_duplicate", dict(VM, unique_identifier=" sn1 "), DUP, HW
    yield "installation_duplicate", dict(SW, installation_id="app1"), DUP, SW
    yield "known_purchase", dict(
        SW, supplier="Vendor", purchase_date="2024-02-29", cost=5
    ), OK, None


rows(Partitions, "EP", partitions())

from wkpk1.test.registration_flows import Flow, answers


class Channels(Flow):
    def test_ep_055_distinct_identifier_domains(self):
        """US01-EP-055 #2 EP run • blank inventory, same identifier in distinct categories allowed, alternate hardware duplicate rejected."""
        self.start()
        laptop = dict(HW, warranty_expiry="2027-01-01")
        editor = dict(SW, installation_id=HW["serial_number"])
        other = dict(VM, unique_identifier="vm-unique")
        self.route(other)
        output = self.terminal(*answers(laptop), *answers(editor))
        self.assertEqual(output.count("Registered "), 2)
        self.route(dict(VM, unique_identifier="sn1"), conflict=True)
        self.inventory([laptop, editor, other])

    def test_ep_056_invalid_inventory_states(self):
        """US01-EP-056 #2 EP load_db • non-object root or collection must reject startup without rewriting either input."""
        from database import db_json

        self.trace = []
        for raw in ("null", '{"software_assets":[]}'):
            db_json.DB_FILE_PATH.write_text(raw)
            with self.assertRaises(ValueError) as caught:
                db_json.load_db()
            self.assertEqual(db_json.DB_FILE_PATH.read_text(), raw)
            self.trace.append(dict(raw=raw, error=str(caught.exception)))
