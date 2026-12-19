"""US-04 #5 • real API dependency and service date guards."""

from copy import deepcopy
from datetime import datetime, timezone
from unittest.mock import patch

import pytest

from wkpk1.test.custody import assign, inventory, unchanged, check_holder
from fastapi import FastAPI
from fastapi.testclient import TestClient

from routes.asset import router
from wkpk1.test.registration import (
    HW,
    HardwareRegistrationRequest,
    Registration,
    db_json,
    service,
)


class AllocationGuards(Registration):
    def setUp(self):
        super().setUp()
        db_json.DB["employees"]["E1"] = {"status": "Active"}
        self.key = service.register_asset(HardwareRegistrationRequest(**HW), "2")[
            "asset_id"
        ]
        app = FastAPI()
        app.include_router(router)
        self.client = self.enterContext(TestClient(app))
        self.url = f"/assets/{self.key}/assign"

    def test_manager_identity_required_for_creation_and_lookup(self):
        before = deepcopy(db_json.DB)
        for user, status in [
            (None, 401),
            ({"role": "Employee", "user_id": "3"}, 403),
            ({"role": "Asset Manager"}, 401),
        ]:
            with self.subTest(user=user):
                self.client.app_state["user"] = user
                self.assertEqual(
                    self.client.post(self.url, json={"employee_id": "E1"}).status_code,
                    status,
                )
                self.assertEqual(self.client.get(self.url + "ment").status_code, status)
                self.assertEqual(db_json.DB, before)
        self.assertEqual(db_json.load_db(), before)
        self.client.app_state["user"] = {"role": "Asset Manager", "user_id": "42"}
        self.assertEqual(
            self.client.get("/assets/HW-MISSING/assignment").status_code, 404
        )
        response = self.client.post(self.url, json={"employee_id": "E1"})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["assigned_by"], "42")
        self.assertEqual(self.client.get(self.url + "ment").json(), response.json())

    def test_due_date_expires_between_validation_and_assignment(self):
        self.client.app_state["user"] = {"role": "Asset Manager", "user_id": "42"}
        before = deepcopy(db_json.DB)
        with patch("models.asset_request.datetime") as validator, patch(
            "services.asset_service.datetime"
        ) as writer:
            validator.now.return_value = datetime(
                2026, 1, 1, 23, 59, 59, tzinfo=timezone.utc
            )
            writer.now.return_value = datetime(2026, 1, 2, tzinfo=timezone.utc)
            response = self.client.post(
                self.url, json={"employee_id": "E1", "due_date": "2026-01-01"}
            )
        self.assertEqual(response.status_code, 422)
        self.assertEqual(
            response.json()["detail"], "Due date cannot precede assignment date"
        )
        self.assertEqual(db_json.DB, before)
        self.assertEqual(db_json.load_db(), before)


# OR short-circuits from left to right. Each row changes one blocking fact.
@pytest.mark.parametrize("guard", ["status", "employee", "active", "none"])
def test_availability_terms(inventory, guard):
    key = inventory["Software"]
    asset = service.find_assignment_asset(key)
    if guard == "status":
        asset["status"] = "Under Maintenance"
    elif guard == "employee":
        asset["assigned_employee_id"] = "E2"
    elif guard == "active":
        db_json.DB["asset_assignments"]["prior"] = {"asset_id": key, "status": "Active"}
    db_json.save_db()
    if guard == "none":
        assign(key)
        check_holder(key, "E1", "ASSET_ASSIGNED")
    else:
        with unchanged(service.AssetAssignmentConflict):
            assign(key)


@pytest.mark.parametrize("actor", [None, "", "   "])
def test_absent_or_stripped_actor(inventory, actor):
    with unchanged(PermissionError):
        assign(inventory["Hardware"], actor=actor)


def test_optional_assignment_date_and_required_employee(inventory):
    """Blank employee repeats, blank date defaults, blank due date stays absent."""
    from wkpk1.test.custody import menu_session

    key = inventory["Hardware"]
    before = datetime.now(timezone.utc).date()
    text = menu_session(["1", key, "", "E1", "", "", "", "", "2", key])
    assert "This field is required" in text
    check_holder(key, "E1", "ASSET_ASSIGNED")
    row = service.get_current_asset_assignment(key)
    assert (
        before.isoformat()
        <= row["assignment_date"]
        <= datetime.now(timezone.utc).date().isoformat()
    )
    assert row["due_date"] is None
