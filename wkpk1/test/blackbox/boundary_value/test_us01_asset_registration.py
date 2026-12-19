from wkpk1.test.registration import HW, SW, INVALID, OK, Registration, rows


class Boundaries(Registration):
    """#2 NonBlank, schema limits and finite non-negative cost."""


def boundaries():
    for key in ("title", "location"):
        for size in (0, 1, 2, 75, 149, 150, 151):
            yield f"{key}_{size}", dict(HW, **{key: "a" * size}), (
                OK if 1 <= size <= 150 else INVALID
            ), None
    for key in (
        "manufacturer",
        "model",
        "serial_number",
        "supplier",
        "unique_identifier",
    ):
        for size in (0, 1, 2):
            yield f"{key}_{size}", dict(HW, **{key: "x" * size}), (
                OK if size else INVALID
            ), None
    for key in ("vendor", "product", "version", "installation_id"):
        for size in (0, 1, 2):
            yield f"{key}_{size}", dict(SW, **{key: "x" * size}), (
                OK if size else INVALID
            ), None
    for key in ("purchase_date", "warranty_expiry"):
        for day in (28, 29, 30):
            yield f"{key}_leap_{day}", dict(HW, **{key: f"2024-02-{day}"}), (
                OK if day <= 29 else INVALID
            ), None
    for name, cost in (
        ("below", -0.01),
        ("minimum", 0),
        ("above", 0.01),
        ("typical", 500),
    ):
        yield "cost_" + name, dict(HW, cost=cost), INVALID if cost < 0 else OK, None


rows(Boundaries, "BV", boundaries())

from wkpk1.test.registration_flows import Flow, answers


class Limits(Flow):
    def test_bv_052_terminal_limits(self):
        """US01-BV-052 #2 BV run • length 151 rejected, lengths 150 and 1 accepted, first and last occupied identifiers reject duplicates."""
        self.start()
        first = dict(HW, title="X" * 150, location="Z", cost=0)
        second = dict(HW, title="A", serial_number="S", location="Y" * 150)
        app = dict(SW, installation_id="I")
        self.route(first)
        session = self.terminal(
            *answers(dict(first, title="X" * 151)), *answers(second), *answers(app)
        )
        self.assertIn("150", session)
        self.assertEqual(session.count("Registered "), 2)
        for item in (first, second, app):
            self.route(item, conflict=True)
        self.inventory([first, second, app])

    def test_bv_053_minimum_details(self):
        """US01-BV-053 #2 BV validate_hardware • zero identifiers or one physical detail is below the minimum."""
        from wkpk1.test.registration import INVALID

        self.trace = []
        for key in ("serial_number", "manufacturer"):
            data = dict(HW)
            del data[key]
            self.check_registration(data, INVALID)
            self.trace.append(dict(omitted=key, result=self.actual))
