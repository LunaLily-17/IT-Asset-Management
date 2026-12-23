"""US-01 test case factory. Each row becomes an independently selectable unittest."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from pydantic import ValidationError

from database import db_json
from models.asset_request import (
    HardwareRegistrationRequest,
    SoftwareRegistrationRequest,
)
from services import asset_service as service

DOCS = Path(__file__).resolve().parents[2] / "docs/testing/issue-2"
HW = dict(
    title="Laptop",
    location="HQ",
    category="Hardware",
    asset_type="Laptop",
    manufacturer="Dell",
    model="Latitude",
    serial_number="SN1",
)
VM = dict(
    title="VM",
    location="HQ",
    category="Hardware",
    asset_type="Virtual Machine",
    unique_identifier="VM1",
)
SW = dict(
    title="Editor",
    location="HQ",
    category="Software",
    asset_type="Application",
    vendor="Vendor",
    product="Editor",
    version="1",
    installation_id="APP1",
)


class Registration(TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.enterContext(
            patch.object(db_json, "DB_FILE_PATH", Path(folder) / "inventory.json")
        )
        self.enterContext(patch.object(db_json, "DB", db_json._empty_db()))
        db_json.save_db()

    def check_registration(self, data, expected, prior=None):
        # Arrange
        def submit(fields):
            cls = (
                SoftwareRegistrationRequest
                if fields.get("category") == "Software"
                else HardwareRegistrationRequest
            )
            return service.register_asset(cls(**fields), performed_by=42)

        if prior:
            submit(prior)
        before = deepcopy(db_json.DB)
        disk = db_json.DB_FILE_PATH.read_bytes()
        # Act
        try:
            record = submit(data)
        except (ValidationError, service.DuplicateAssetIdentifierError) as exc:
            self.actual = type(exc).__name__
            # Assert rejection preserves the complete state
            self.assertEqual(self.actual, expected)
            self.assertEqual(db_json.DB, before)
            self.assertEqual(db_json.DB_FILE_PATH.read_bytes(), disk)
            return
        self.actual = "registered"
        # Assert persistence and audit independently of the returned dictionary
        self.assertEqual(expected, self.actual)
        key = record["asset_id"]
        self.assertTrue(
            key.startswith("SW-" if data["category"] == "Software" else "HW-")
        )
        db = db_json.load_db()
        self.assertEqual(service.get_asset(key), record)
        for field, value in data.items():
            self.assertEqual(record[field], value)
        self.assertEqual(record["status"], "Available")
        self.assertIsNone(record["assigned_employee_id"])
        self.assertFalse(db["asset_assignments"])
        (event,) = db["audit_logs"].values()
        self.assertEqual(
            (event["event_type"], event["asset_id"], event["performed_by"]),
            ("ASSET_REGISTERED", key, "42"),
        )


def rows(cls, technique, cases):
    for index, (purpose, data, expected, prior) in enumerate(cases, 1):

        def test(self, fields=data, outcome=expected, existing=prior):
            self.check_registration(fields, outcome, existing)

        test.case_id = f"US01-{technique}-{index:03}"
        test.inputs = data
        test.precondition = prior or "empty inventory"
        test.expected = expected
        test.__name__ = f"test_{technique.lower()}_{index:03}_{purpose}"
        test.__doc__ = (
            f"{test.case_id} #2 {cls.__module__.split('.')[-2]} • {purpose} • "
            f"request validation → register_asset • prior={test.precondition} "
            f"input={data} expected={expected}"
        )
        setattr(cls, test.__name__, test)


OK = "registered"
INVALID = "ValidationError"
DUP = "DuplicateAssetIdentifierError"
