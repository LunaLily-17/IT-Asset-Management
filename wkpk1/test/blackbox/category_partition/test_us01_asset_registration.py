import re
from wkpk1.test.registration import (
    DOCS,
    DUP,
    HW,
    INVALID,
    OK,
    SW,
    VM,
    Registration,
    rows,
)


class Frames(Registration):
    """#2 Each row comes from the saved TSLGenerator output."""


def frames():
    blocks = re.split(r"Test Case\s+", (DOCS / "registration.tsl").read_text())[1:]
    if len(blocks) != 14:
        raise ValueError("Review the changed registration frame set")
    for number, block in enumerate(blocks, 1):
        fields = dict(re.findall(r"(\w+)\s*:\s*([^\n]+)", block))
        kind = fields.get("Asset", "Physical")
        data = dict({"Physical": HW, "Virtual": VM, "Software": SW}[kind])
        expected, prior = OK, None
        if fields.get("Identifier") == "Missing":
            del data["serial_number"]
            expected = INVALID
        if fields.get("Purchase") == "Negative cost":
            data["cost"] = -1
            expected = INVALID
        if fields.get("Purchase") == "Known":
            data.update(cost=120, supplier="Shop", purchase_date="2026-01-01")
        if fields.get("Inventory") == "Duplicate":
            expected, prior = DUP, data.copy()
        yield f"frame_{number}_{kind}", data, expected, prior


rows(Frames, "CP", frames())

from unittest.mock import patch
from wkpk1.test.registration_flows import Flow, answers


class ChannelFrames(Flow):
    def test_cp_015_channel_frames(self):
        """US01-CP-015 #2 CP run • ten generated channel frames, isolated inventory, reject duplicate or missing model."""
        blocks = re.split(r"Test Case\s+", (DOCS / "channels.tsl").read_text())[1:]
        self.assertEqual(len(blocks), 10)
        results = []
        from database import db_json

        for number, block in enumerate(blocks, 1):
            with self.subTest(frame=number):
                fields = dict(re.findall(r"(\w+)\s*:\s*([^\n]+)", block))
                self.enterContext(
                    patch.object(
                        db_json,
                        "DB_FILE_PATH",
                        db_json.DB_FILE_PATH.parent / str(number) / "inventory.json",
                    )
                )
                self.start()
                item = dict(
                    SW if fields.get("Kind") == "Application" else HW,
                    purchase_date="2025-12-31",
                )
                if item["category"] == "Hardware":
                    item["warranty_expiry"] = "2027-12-31"
                if fields.get("Details") == "Missing model":
                    item.pop("model")
                    self.check_registration(item, INVALID)
                    results.append(
                        dict(
                            frame=number,
                            inputs=item,
                            expected=INVALID,
                            actual=self.actual,
                        )
                    )
                    continue
                existing = []
                occupied = fields.get("Inventory") == "Occupied"
                if fields["Inventory"] != "New":
                    key = (
                        "serial_number"
                        if "serial_number" in item
                        else "installation_id"
                    )
                    prior = dict(item, **{key: item[key] if occupied else "other"})
                    self.route(prior)
                    existing.append(prior)
                if fields.get("Channel", "Menu") == "Menu":
                    output = self.terminal(*answers(item))
                    self.assertIn(
                        "already registered" if occupied else "Registered ", output
                    )
                else:
                    self.route(item, conflict=occupied)
                self.inventory(existing if occupied else existing + [item])
                results.append(
                    dict(
                        frame=number,
                        inputs=item,
                        choices=fields,
                        expected="duplicate" if occupied else "success",
                        actual=self.trace,
                    )
                )
        self.trace = results
