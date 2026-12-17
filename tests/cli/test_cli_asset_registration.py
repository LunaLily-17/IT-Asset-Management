import pytest

from database import db_json
from tests_support import PASSWORD


HARDWARE = ("1", "Laptop", "Office laptop", "HQ", "", "", "", "Dell", "Latitude", "SN1", "", "")
SOFTWARE = ("2", "Application", "Editor", "HQ", "", "", "", "Vendor", "Editor", "1", "INSTALL1")


def test_registration_persists_assets_and_actor(cli):
    code, output = cli("win", PASSWORD, *HARDWARE, *SOFTWARE, "0", "x")
    assert code == 0
    db = db_json.load_db()
    assert not db["asset_assignments"]
    events = [e for e in db["audit_logs"].values() if e["event_type"] == "ASSET_REGISTERED"]
    assert len(events) == 2
    for collection in ("hardware_assets", "software_assets"):
        asset, = db[collection].values()
        assert f"Registered {asset['asset_id']}" in output
        assert asset["status"] == "Available"
        assert asset["assigned_employee_id"] is None
        event, = [e for e in events if e["asset_id"] == asset["asset_id"]]
        assert event["performed_by"] == "2"
        assert event["timestamp"] == asset["created_at"]


@pytest.mark.parametrize("answers", [HARDWARE, SOFTWARE])
def test_duplicate_does_not_add_asset_or_audit(cli, answers):
    _, output = cli("win", PASSWORD, *answers, *answers, "x")
    assert "already registered" in output
    db = db_json.load_db()
    assert len(db["hardware_assets"]) + len(db["software_assets"]) == 1
    assert sum(e["event_type"] == "ASSET_REGISTERED" for e in db["audit_logs"].values()) == 1


def test_manager_can_rediscover_registered_assets_after_login(cli):
    from copy import deepcopy

    cli("win", PASSWORD, *HARDWARE, *SOFTWARE, "0", "x")
    before = deepcopy(db_json.load_db())
    hardware_id, = before["hardware_assets"]
    software_id, = before["software_assets"]
    search = ("4", software_id, "", "available", "hq", "", "", "install1", "1")
    code, output = cli(
        "win", PASSWORD, "3", *search, "1", *search, "0",
        "5", "HW-MISSING", "5", software_id.lower(), "0", "x",
    )
    assert code == 0
    assert output.index(hardware_id) < output.index(software_id)
    assert "No assets on this page. Try offset 0 to see the first page." in output
    page = output.split("Showing 0 of 1 matching assets.", 1)[1].split("Showing 1 of 1 matching assets.")[0]
    assert software_id in page and hardware_id not in page
    assert "Showing 1 of 1 matching assets." in output
    assert "Asset not found" in output
    assert "Editor" in output.split("Asset details", 1)[1]
    assert "INSTALL1" not in output
    after = db_json.load_db()
    for collection in ("hardware_assets", "software_assets"):
        assert after[collection] == before[collection]
