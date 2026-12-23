"""Deterministic random-based tests for audit search filters and date ranges; seeds are fixed."""
import random
from datetime import date, timedelta

import pytest

from database import db_json
from services import auditor_service as auditor

EVENTS = ["LOGIN_SUCCEEDED", "ASSET_REGISTERED", "ASSET_ASSIGNED", "USER_CREATED", "ASSET_RETURNED"]
ASSETS = ["HW-1", "HW-2", "SW-1"]
USERS = ["1", "2", "5"]


@pytest.fixture
def random_logs(seeded):
    rng = random.Random(2930)
    records = []
    for n in range(60):
        day = date(2026, 12, 1) + timedelta(days=rng.randint(0, 20))
        record = {
            "audit_id": f"AUD-{n:03d}",
            "event_type": rng.choice(EVENTS),
            "performed_by": rng.choice(USERS),
            "timestamp": f"{day.isoformat()}T{rng.randint(0, 23):02d}:00:00+00:00",
            "asset_id": rng.choice(ASSETS),
        }
        records.append(record)
    with db_json.DB_LOCK:
        for record in records:
            db_json.DB["audit_logs"][record["audit_id"]] = record
        db_json.save_db()
    return records


def test_random_asset_filter_returns_only_that_asset(random_logs):
    rng = random.Random(2931)
    for _ in range(20):
        asset = rng.choice(ASSETS + ["HW-404"])
        found = auditor.search_logs(asset=asset)
        expected = [r["audit_id"] for r in random_logs if r["asset_id"] == asset]
        assert sorted(e["audit_id"] for e in found) == sorted(expected)


def test_random_action_and_user_filters_match_the_records(random_logs):
    rng = random.Random(2932)
    for _ in range(20):
        action = rng.choice(["ASSET", "USER", "LOGIN", "NOPE"])
        user = rng.choice(USERS)
        found = auditor.search_logs(user=user, action=action)
        expected = [r["audit_id"] for r in random_logs
                    if r["performed_by"] == user and action in r["event_type"]]
        assert sorted(e["audit_id"] for e in found) == sorted(expected)


def test_random_date_ranges_keep_only_days_inside(random_logs):
    rng = random.Random(2933)
    for _ in range(20):
        a, b = sorted(rng.randint(0, 22) for _ in range(2))
        start = date(2026, 12, 1) + timedelta(days=a)
        end = date(2026, 12, 1) + timedelta(days=b)
        found = auditor.search_logs(date_from=start, date_to=end)
        for entry in found:
            assert start <= date.fromisoformat(entry["timestamp"][:10]) <= end
        expected = [r for r in random_logs
                    if start <= date.fromisoformat(r["timestamp"][:10]) <= end]
        assert len(found) == len(expected)


def test_random_reversed_date_ranges_are_rejected(random_logs):
    rng = random.Random(2934)
    for _ in range(10):
        a = rng.randint(1, 20)
        b = rng.randint(0, a - 1)
        with pytest.raises(ValueError):
            auditor.search_logs(date_from=date(2026, 12, 1) + timedelta(days=a),
                                date_to=date(2026, 12, 1) + timedelta(days=b))
