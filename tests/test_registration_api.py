"""Exercise registration independently of other role routers."""
from unittest.mock import patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from database import db_json
from routes.asset import router


@pytest.mark.parametrize("payload, identifier", [
    (dict(category="Hardware", asset_type="Virtual Machine", unique_identifier="VM1"),
     "unique_identifier"),
    (dict(category="Software", asset_type="Application", vendor="Vendor", product="Editor",
          version="1", installation_id="APP1"), "installation_id"),
])
def test_registration_and_retrieval(data_dir, payload, identifier):
    app = FastAPI()
    app.include_router(router)
    with TestClient(app) as client:
        assert client.post("/assets", json=payload).status_code == 422
        payload = dict(payload, title="Test asset", location="HQ")
        for extra in ({"status": "Assigned"}, {"asset_id": "HW-123"}, {"employee_id": "E001"}):
            assert client.post("/assets", json={**payload, **extra}).status_code == 422
        assert not any(db_json.DB.values())

        with patch.object(db_json, "save_db", side_effect=OSError("disk full")):
            with pytest.raises(OSError, match="disk full"):
                client.post("/assets", json=payload)
        assert not any(db_json.DB.values())

        response = client.post("/assets", json=payload)
        assert response.status_code == 201
        asset = response.json()
        assert asset["status"] == "Available"
        saved = db_json.DB_FILE_PATH.read_bytes()
        duplicate = {**payload, identifier: payload[identifier].lower()}
        assert client.post("/assets", json=duplicate).status_code == 409
        assert db_json.DB_FILE_PATH.read_bytes() == saved
        db_json.load_db()
        result = client.get(f"/assets/{asset['asset_id']}")
        assert result.status_code == 200
        for key in ("asset_id", "category", "title", "location", "status"):
            assert result.json()[key] == asset[key]
        assert asset["assigned_employee_id"] is None
        assert len(db_json.DB["audit_logs"]) == 1
        assert not db_json.DB["asset_assignments"]
