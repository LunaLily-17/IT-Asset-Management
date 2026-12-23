"""Loop testing: zero, one and many records in the Auditor's scans over logs and assignments."""
from database import db_json
from services import auditor_service as auditor


def put(collection, key, record):
    with db_json.DB_LOCK:
        db_json.DB[collection][key] = record
        db_json.save_db()


def test_log_scan_zero_one_many(data_dir):
    added = 0
    for count in (0, 1, 5):
        for n in range(added, count):
            put("audit_logs", f"AUD-{n}", {"audit_id": f"AUD-{n}", "event_type": "ASSET_REGISTERED",
                                           "performed_by": "2", "asset_id": "HW-1",
                                           "timestamp": f"2026-12-{n + 1:02d}T08:00:00+00:00"})
        added = count
        shown, total = auditor.view_logs()
        assert total == count
        assert len(shown) == count
        assert len(auditor.search_logs(asset="HW-1")) == count


def test_incomplete_scan_zero_one_many(data_dir):
    for count in (0, 1, 3):
        for n in range(count):
            put("audit_logs", f"AUD-M{n}", {"audit_id": f"AUD-M{n}", "event_type": "LOGIN_SUCCEEDED",
                                            "timestamp": "2026-12-01T08:00:00+00:00"})
        assert len(auditor.incomplete_entries()) == count


def test_consistency_assignment_loop_zero_one_many(seeded):
    put("hardware_assets", "HW-1", {"asset_id": "HW-1", "title": "Dell", "status": "Assigned",
                                    "assigned_employee_id": "E001"})
    for count in (0, 1, 3):
        for n in range(count):
            put("asset_assignments", f"ASG-{n}", {"assignment_id": f"ASG-{n}", "asset_id": "HW-1",
                                                 "employee_id": "E001", "status": "Active",
                                                 "assignment_date": "2026-12-01"})
        kinds = [i["type"] for i in auditor.check_consistency()]
        if count == 0:
            assert kinds == ["ASSIGNED_WITHOUT_ASSIGNMENT", "HOLDER_WITHOUT_ASSIGNMENT"]
        elif count == 1:
            assert kinds == []
        else:
            assert "MULTIPLE_ACTIVE_ASSIGNMENTS" in kinds


def test_custody_overlap_loop_with_several_assignments(seeded):
    put("hardware_assets", "HW-1", {"asset_id": "HW-1", "title": "Dell", "status": "Assigned"})
    for n, day in enumerate(["2026-12-01", "2026-12-02", "2026-12-03"]):
        put("asset_assignments", f"ASG-{n}", {"assignment_id": f"ASG-{n}", "asset_id": "HW-1",
                                             "employee_id": "E001", "status": "Active",
                                             "assignment_date": day})
    problems = auditor.custody_trail("HW-1")["problems"]
    assert "3 assignments are active at the same time" in problems
