"""Category partitioning for event types, export formats and incomplete-entry kinds."""
import json

import pytest

from database import db_json
from services import auditor_service as auditor


def put(collection, key, record):
    with db_json.DB_LOCK:
        db_json.DB[collection][key] = record
        db_json.save_db()


def put_entry(audit_id, event_type, **details):
    entry = {"audit_id": audit_id, "event_type": event_type,
             "performed_by": "1", "timestamp": "2026-12-05T08:00:00+00:00"}
    entry.update(details)
    put("audit_logs", audit_id, entry)
    return entry


@pytest.fixture
def logs(seeded):
    put_entry("AUD-1", "LOGIN_SUCCEEDED")
    put_entry("AUD-2", "ASSET_UPDATED", asset_id="HW-1",
              changes={"location": {"old": "Office", "new": "Lab"}})
    put_entry("AUD-3", "MAINTENANCE_STARTED", asset_id="HW-1")
    put_entry("AUD-4", "LICENCE_RENEWED", asset_id="HW-1")
    put_entry("AUD-5", "USER_ROLE_ASSIGNED", target_user_id=6,
              previous_role="Employee", new_role="Auditor")
    return seeded


def test_each_asset_change_category_is_listed(logs):
    actions = [row["action"] for row in auditor.asset_changes("HW-1")["changes"]]
    for event in ("ASSET_UPDATED", "MAINTENANCE_STARTED", "LICENCE_RENEWED"):
        assert event in actions


def test_non_asset_categories_are_left_out_of_asset_changes(logs):
    actions = [row["action"] for row in auditor.asset_changes("HW-1")["changes"]]
    assert "LOGIN_SUCCEEDED" not in actions
    assert "USER_ROLE_ASSIGNED" not in actions


def test_account_event_category_shows_the_role_change(logs):
    rows = auditor.account_activity()
    assert [r["action"] for r in rows] == ["USER_ROLE_ASSIGNED"]
    assert rows[0]["change"] == "role Employee -> Auditor"


def test_each_export_format_category(logs):
    entries = auditor.search_logs()
    assert len(json.loads(auditor.export_records(entries, "json"))) == 5
    assert auditor.export_records(entries, "csv").splitlines()[0].startswith(
        "audit_id,timestamp,event_type")


def test_incomplete_entry_categories(data_dir):
    cases = [
        ({"audit_id": "AUD-X", "event_type": "LOGIN_SUCCEEDED",
          "timestamp": "2026-12-05T08:00:00+00:00"}, ["performed_by"]),
        ({"audit_id": "AUD-X", "event_type": "ASSET_ASSIGNED", "performed_by": "2",
          "timestamp": "2026-12-05T08:00:00+00:00"}, ["asset_id", "employee_id"]),
        ({"audit_id": "AUD-X", "event_type": "USER_UPDATED", "performed_by": "1",
          "timestamp": "2026-12-05T08:00:00+00:00"}, ["target_user_id"]),
        ({"_malformed": True, "_value": "bad"}, ["whole entry (not a record)"]),
    ]
    for entry, missing in cases:
        assert auditor.missing_fields(entry) == missing
