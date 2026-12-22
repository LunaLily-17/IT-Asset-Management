"""Equivalence partitioning: valid and invalid classes of Auditor search, date and export inputs."""
from datetime import date

import pytest

from database import db_json
from services import auditor_service as auditor


def put_entry(audit_id, event_type, performed_by="2", timestamp="2026-12-05T08:00:00+00:00", **details):
    entry = {"audit_id": audit_id, "event_type": event_type,
             "performed_by": performed_by, "timestamp": timestamp}
    entry.update(details)
    with db_json.DB_LOCK:
        db_json.DB["audit_logs"][audit_id] = entry
        db_json.save_db()


@pytest.fixture
def logs(seeded):
    put_entry("AUD-1", "LOGIN_SUCCEEDED", "2", "2026-12-01T08:00:00+00:00")
    put_entry("AUD-2", "ASSET_REGISTERED", "2", "2026-12-02T08:00:00+00:00", asset_id="HW-1")
    put_entry("AUD-3", "ASSET_ASSIGNED", "2", "2026-12-05T08:00:00+00:00",
              asset_id="HW-1", employee_id="E001")
    put_entry("AUD-4", "USER_CREATED", "1", "2026-12-07T08:00:00+00:00", target_user_id=6)
    return seeded


def ids(entries):
    return [e.get("audit_id") for e in entries]


@pytest.mark.parametrize("user", ["win", "2"])
def test_user_filter_valid_partition(logs, user):
    # A username, the same username in capitals, or the user ID all mean the same account.
    assert ids(auditor.search_logs(user=user)) == ["AUD-3", "AUD-2", "AUD-1"]


def test_user_filter_unknown_partition_finds_nothing(logs):
    assert auditor.search_logs(user="nobody") == []


def test_asset_filter_matching_and_non_matching_partitions(logs):
    assert ids(auditor.search_logs(asset="hw-1")) == ["AUD-3", "AUD-2"]
    assert auditor.search_logs(asset="HW-999") == []


def test_timestamp_valid_missing_and_invalid_partitions(data_dir):
    cases = [
        ("2026-12-10T09:00:00+00:00", "2026-12-10 09:00:00"),
        ("2026-12-10T09:00:00Z", "2026-12-10 09:00:00"),
        (None, "(missing)"),
        ("yesterday", "(invalid: yesterday)"),
    ]
    for value, expected in cases:
        assert auditor.format_timestamp(value) == expected


def test_export_format_valid_and_invalid_partitions(logs):
    entries = auditor.search_logs(asset="HW-1")
    assert auditor.export_records(entries, "csv").startswith("audit_id,")
    assert auditor.export_records(entries, "json").lstrip().startswith("[")
    with pytest.raises(ValueError, match="csv or json"):
        auditor.export_records(entries, "xml")
