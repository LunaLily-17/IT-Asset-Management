"""Boundary value analysis for audit date ranges, the view limit and the export format."""
from datetime import date

import pytest

from database import db_json
from services import auditor_service as auditor


def put_entry(audit_id, timestamp):
    with db_json.DB_LOCK:
        db_json.DB["audit_logs"][audit_id] = {
            "audit_id": audit_id, "event_type": "LOGIN_SUCCEEDED",
            "performed_by": "2", "timestamp": timestamp,
        }
        db_json.save_db()


@pytest.fixture
def logs(seeded):
    put_entry("AUD-1", "2026-12-04T23:59:59+00:00")
    put_entry("AUD-2", "2026-12-05T00:00:00+00:00")
    put_entry("AUD-3", "2026-12-07T23:59:59+00:00")
    put_entry("AUD-4", "2026-12-08T00:00:00+00:00")
    return seeded


def ids(entries):
    return sorted(e["audit_id"] for e in entries)


def test_dates_on_both_ends_of_the_range_are_included(logs):
    found = auditor.search_logs(date_from=date(2026, 12, 5), date_to=date(2026, 12, 7))
    assert ids(found) == ["AUD-2", "AUD-3"]


def test_same_from_and_to_date_is_allowed(logs):
    found = auditor.search_logs(date_from=date(2026, 12, 5), date_to=date(2026, 12, 5))
    assert ids(found) == ["AUD-2"]


def test_to_date_one_day_before_from_date_is_rejected(logs):
    with pytest.raises(ValueError, match="before the 'from' date"):
        auditor.search_logs(date_from=date(2026, 12, 7), date_to=date(2026, 12, 6))


@pytest.mark.parametrize("limit, expected", [(1, 1), (None, 4)])
def test_view_limit_boundaries(logs, limit, expected):
    shown, total = auditor.view_logs(limit=limit)
    assert len(shown) == expected
    assert total == 4


def test_export_format_boundary_between_csv_and_other_formats(logs):
    entries = auditor.search_logs()
    assert auditor.export_records(entries).count("\n") == len(entries) + 1
    with pytest.raises(ValueError):
        auditor.export_records(entries, "CSV")
