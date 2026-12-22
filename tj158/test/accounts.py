"""System Administrator test case base. Each test gets its own temporary data folder,
so the real database/ files are never touched.
"""

import copy
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from database import db_json
from database.user_repository import UserRepository
from services.system_admin_service import seed_reference_data
from services.user_service import UserService

PASSWORD = "Passw0rd!23"
OTHER_PASSWORD = "Anoth3rPass"

# Demo accounts in the same order as database/seed.py
DEMO_USERS = [
    ("tino", "Tino Joseph", "tino@example.com", "System Administrator", None),
    ("win", "Kyi Phyu Win", "win@example.com", "Asset Manager", None),
    ("franklin", "Franklin Nosike", "franklin@example.com", "Employee", "E001"),
    ("alex", "Alex Morgan", "alex@example.com", "Employee", "E002"),
    ("rohit", "Rohit", "rohit@example.com", "Auditor", None),
]

NEW_USER = dict(
    username="sam",
    full_name="Sam Leaver",
    email="sam@example.com",
    role="Employee",
    password="Secur3pass",
    employee_id="E003",
)

CREATED = "created"
UPDATED = "updated"
REJECTED = "ValueError"
MISSING = "LookupError"


class Accounts(TestCase):
    """A separate users file and database in a temporary folder, filled with the five demo accounts."""

    seed_demo = True

    def setUp(self):
        self.folder = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, {"ITAM_DATA_DIR": str(self.folder)}))
        self.enterContext(patch.object(db_json, "DB_FILE_PATH", self.folder / "itam_db.json"))
        self.enterContext(patch.object(db_json, "DB", db_json._empty_db()))
        db_json.save_db()
        seed_reference_data()
        self.repository = UserRepository(self.folder / "users.json")
        self.audit_events = []
        self.users = UserService(self.repository, audit_logger=self.record_audit)
        if self.seed_demo:
            for username, full_name, email, role, employee_id in DEMO_USERS:
                self.users.create_user(
                    username, full_name, email, role,
                    password=PASSWORD, employee_id=employee_id, performed_by="seed",
                )
        self.audit_events.clear()
        self.trace = []

    def record_audit(self, event, actor, **details):
        self.audit_events.append((event, actor, details))

    # ------------------------------------------------------------- helpers
    def user(self, username):
        return self.repository.get_by_username(username)

    def user_id(self, username):
        return self.user(username).user_id

    def stored_users(self):
        return json.loads((self.folder / "users.json").read_text())

    def snapshot(self):
        """A copy of the users file and the database, used to check that nothing changed."""
        return (self.folder / "users.json").read_bytes(), copy.deepcopy(db_json.DB)

    def assert_unchanged(self, before):
        self.assertEqual(self.snapshot(), before)

    def create(self, **fields):
        data = dict(NEW_USER, **fields)
        return self.users.create_user(performed_by="1", **data)

    def check_creation(self, data, expected, prior=None):
        """Create an account and compare the outcome with the expected result."""
        if prior:
            self.create(**prior)
        before = self.snapshot()
        fields = {k: data.get(k) for k in ("username", "full_name", "email", "role")}
        fields.update({k: v for k, v in data.items() if k not in fields})
        try:
            record = self.users.create_user(performed_by="1", **fields)
        except ValueError as exc:
            self.actual = type(exc).__name__
            # A rejected request must leave users and database exactly as they were
            self.assertEqual(self.actual, expected)
            self.assert_unchanged(before)
            self.trace.append(dict(input=data, expected=expected, observed=self.actual))
            return None
        self.actual = CREATED
        self.assertEqual(expected, self.actual)
        saved = self.repository.get_by_id(record.user_id)
        self.assertEqual(saved.username, str(data.get("username")).strip())
        self.assertEqual(saved.email, str(data["email"]).strip())
        self.assertEqual(saved.role, str(data["role"]).strip())
        self.assertTrue(saved.active)
        if data.get("password") is not None:
            self.assertTrue(saved.password_hash.startswith("pbkdf2_sha256$"))
            self.assertNotIn(data["password"], saved.password_hash)
        self.assertEqual(self.audit_events[-1][0], "USER_CREATED")
        self.trace.append(dict(input=data, expected=expected, observed=self.actual))
        return record

    def events(self, event_type):
        return [e for e in self.audit_events if e[0] == event_type]


def rows(cls, technique, cases):
    """Turn each (purpose, data, expected, prior) row into its own test method."""
    for index, (purpose, data, expected, prior) in enumerate(cases, 1):

        def test(self, fields=data, outcome=expected, existing=prior):
            self.check_creation(fields, outcome, existing)

        test.case_id = f"SA20-{technique}-{index:03}"
        test.inputs = data
        test.precondition = prior or "five demo accounts"
        test.expected = expected
        test.__name__ = f"test_{technique.lower()}_{index:03}_{purpose}"
        test.__doc__ = (
            f"{test.case_id} #20 {cls.__module__.split('.')[-2]} • {purpose} • "
            f"create_user validation • prior={test.precondition} "
            f"input={data} expected={expected}"
        )
        setattr(cls, test.__name__, test)


def audit_log_events():
    return [e["event_type"] for e in db_json.DB["audit_logs"].values()]
