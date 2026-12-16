"""US-04 #5 • real API dependency and service date guards."""

from copy import deepcopy
from datetime import datetime, timezone
from unittest.mock import patch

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
