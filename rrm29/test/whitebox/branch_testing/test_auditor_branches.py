"""Branch testing for found/missing records, malformed entries and export branches."""
import json

import pytest

from database import db_json
from services import auditor_service as auditor


def put(collection, key, record):
    with db_json.DB_LOCK:
        db_json.DB[collection][key] = record
        db_json.save_db()


@pytest.fixture
def logs(seeded):
    put("audit_logs", "AUD-1", {"audit_id": "AUD-1", "event_type": "ASSET_REGISTERED",
                                "performed_by": "2", "timestamp": "2026-12-02T08:00:00+00:00",
                                "asset_id": "HW-1"})
    put("hardware_assets", "HW-1", {"asset_id": "HW-1", "title": "Dell", "status": "Available"})
    return seeded


def test_find_entry_found_and_missing_branches(logs):
    assert auditor.find_entry("AUD-1")["audit_id"] == "AUD-1"
    assert auditor.find_entry("AUD-NONE") is None


def test_asset_changes_known_and_unknown_branches(logs):
    assert auditor.asset_changes("HW-1")["asset_id"] == "HW-1"
    assert auditor.asset_changes("HW-NONE") is None


def test_custody_trail_known_and_unknown_branches(logs):
    assert auditor.custody_trail("hw-1")["asset_id"] == "HW-1"
    assert auditor.custody_trail("HW-NONE") is None


def test_malformed_entry_branch_is_kept_and_flagged(logs):
    put("audit_logs", "AUD-BAD", "not a record")
    malformed = [e for e in auditor.all_entries() if e.get("_malformed")]
    assert len(malformed) == 1
    assert auditor.display_rows(malformed)[0]["action"] == "(invalid entry)"
    assert auditor.incomplete_entries()[0]["missing_fields"] == "whole entry (not a record)"
    assert all(not e.get("_malformed") for e in auditor.search_logs())


def test_export_json_csv_and_invalid_branches(logs):
    entries = auditor.search_logs()
    assert json.loads(auditor.export_records(entries, "json"))[0]["audit_id"] == "AUD-1"
    assert "AUD-1" in auditor.export_records(entries, "csv")
    with pytest.raises(ValueError):
        auditor.export_records(entries, "pdf")


def test_save_text_file_and_folder_branches(tmp_path):
    assert auditor.save_text(tmp_path / "a.txt", "ok").read_text() == "ok"
    with pytest.raises(ValueError, match="folder"):
        auditor.save_text(tmp_path, "no")
