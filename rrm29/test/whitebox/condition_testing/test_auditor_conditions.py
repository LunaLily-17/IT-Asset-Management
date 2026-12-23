"""Condition testing: vary each part of the Auditor filter and date conditions on its own."""
from datetime import date

import pytest

from database import db_json
from services import auditor_service as auditor

ENTRY = {"audit_id": "AUD-3", "event_type": "ASSET_ASSIGNED", "performed_by": "2",
         "timestamp": "2026-12-05T08:00:00+00:00", "asset_id": "HW-1", "employee_id": "E001"}


@pytest.fixture
def logs(seeded):
    with db_json.DB_LOCK:
        db_json.DB["audit_logs"]["AUD-3"] = dict(ENTRY)
        db_json.save_db()
    return seeded


def test_each_filter_condition_on_its_own(logs):
    # Each row changes one filter; the last column says whether the entry should still match.
    cases = [
        ({}, True),
        ({"user": "2"}, True),
        ({"user": "1"}, False),
        ({"action": "RETURNED"}, False),
        ({"asset": "HW-1"}, True),
        ({"asset": "HW-2"}, False),
        ({"date_from": date(2026, 12, 5)}, True),
        ({"date_from": date(2026, 12, 6)}, False),
        ({"date_to": date(2026, 12, 4)}, False),
        ({"audit_ids": ["AUD-9"]}, False),
    ]
    for filters, matches in cases:
        assert auditor.matches_filters(dict(ENTRY), **filters) is matches


def test_malformed_entry_condition_never_matches(logs):
    assert auditor.matches_filters({"_malformed": True, "_value": "x"}) is False


def test_date_range_conditions(logs):
    # Only "both dates given and 'to' before 'from'" is rejected; a missing date skips the check.
    with pytest.raises(ValueError):
        auditor.check_date_range(date(2026, 12, 5), date(2026, 12, 4))
    auditor.check_date_range(date(2026, 12, 5), date(2026, 12, 5))
    auditor.check_date_range(None, date(2026, 12, 4))
