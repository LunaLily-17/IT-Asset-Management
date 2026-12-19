from copy import deepcopy
from datetime import date, datetime, timezone
from uuid import uuid4

from database import db_json
from services import asset_service, audit_service


class EmployeeAssetNotAssigned(LookupError):
    pass


class EmployeeRequestNotFound(LookupError):
    pass


class EmployeeRequestConflict(ValueError):
    pass


REQUEST_TYPES = {"Support", "Replacement", "Lost or Stolen", "Temporary Loan", "Return"}
REQUEST_STATUSES = {"Submitted", "In Progress", "Approved", "Rejected", "Completed"}
RETURN_CONDITIONS = {"Good", "Fair", "Poor", "Damaged"}


def _employee_id(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Employee ID is required")
    return value.strip()


def _text(value, field, limit=2000):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} is required")
    value = value.strip()
    if len(value) > limit:
        raise ValueError(f"{field} must be {limit} characters or fewer")
    return value


def _active_assignment(employee_id, asset_id):
    employee_id = _employee_id(employee_id)
    if not isinstance(asset_id, str) or not asset_id.strip():
        raise ValueError("Asset ID is required")
    asset_id = asset_id.strip().upper()
    assignments = asset_service.get_employee_active_assignments(employee_id)
    assignment = next((row for row in assignments if row["asset"].get("asset_id") == asset_id), None)
    if assignment is None:
        raise EmployeeAssetNotAssigned("That asset is not currently assigned to your account")
    return assignment, asset_id


def get_my_assigned_assets(employee_id):
    return asset_service.get_employee_active_assignments(_employee_id(employee_id))


def get_my_asset_details(employee_id, asset_id):
    assignment, asset_id = _active_assignment(employee_id, asset_id)
    asset = asset_service.get_asset(asset_id)
    if asset is None:
        raise EmployeeAssetNotAssigned("The assigned asset could not be found in the inventory")
    permitted = (
        "asset_id", "title", "category", "asset_type", "location", "status",
        "manufacturer", "model", "vendor", "product", "version", "supplier",
        "purchase_date", "warranty_expiry", "updated_at",
    )
    result = {key: deepcopy(asset[key]) for key in permitted if key in asset}
    result["assignment"] = {key: deepcopy(assignment.get(key)) for key in (
        "assignment_id", "assignment_date", "due_date", "condition_at_handover", "status"
    )}
    return result


def _new_request(db, employee_id, request_type, description, asset_id=None, details=None):
    request_id = f"ERQ-{uuid4().hex.upper()}"
    now = datetime.now(timezone.utc).isoformat()
    record = {
        "request_id": request_id,
        "employee_id": employee_id,
        "request_type": request_type,
        "asset_id": asset_id,
        "description": description,
        "details": deepcopy(details or {}),
        "status": "Submitted",
        "submitted_at": now,
        "updated_at": now,
        "reviewed_by": None,
        "review_notes": None,
    }
    db["employee_requests"][request_id] = record
    return deepcopy(record)


def _submit(employee_id, request_type, description, asset_id=None, details=None):
    employee_id = _employee_id(employee_id)
    if request_type not in REQUEST_TYPES:
        raise ValueError("Unsupported employee request type")
    description = _text(description, "Description")
    if asset_id is not None:
        _, asset_id = _active_assignment(employee_id, asset_id)
    with db_json.transaction() as db:
        employee = db["employees"].get(employee_id)
        if employee is None or employee.get("status") != "Active":
            raise PermissionError("An active employee account is required")
        record = _new_request(db, employee_id, request_type, description, asset_id, details)
        audit = audit_service.new_audit_entry(
            "EMPLOYEE_REQUEST_SUBMITTED", employee_id, request_id=record["request_id"],
            request_type=request_type, asset_id=asset_id,
        )
        db["audit_logs"][audit["audit_id"]] = audit
        return record


def submit_support_request(employee_id, asset_id, issue, urgency="Normal"):
    if urgency not in {"Low", "Normal", "High", "Urgent"}:
        raise ValueError("Urgency must be Low, Normal, High or Urgent")
    return _submit(employee_id, "Support", issue, asset_id, {"urgency": urgency})


def submit_replacement_request(employee_id, asset_id, reason):
    return _submit(employee_id, "Replacement", reason, asset_id)


def acknowledge_asset_receipt(employee_id, asset_id, condition, notes=None):
    assignment, asset_id = _active_assignment(employee_id, asset_id)
    if condition not in {"Good", "Fair", "Poor", "Damaged"}:
        raise ValueError("Condition must be Good, Fair, Poor or Damaged")
    if notes is not None and (not isinstance(notes, str) or len(notes.strip()) > 1000):
        raise ValueError("Notes must be 1000 characters or fewer")
    with db_json.transaction() as db:
        existing = next((row for row in db["asset_acknowledgements"].values()
                         if row.get("assignment_id") == assignment["assignment_id"]), None)
        if existing:
            raise EmployeeRequestConflict("Receipt has already been acknowledged for this assignment")
        acknowledgement_id = f"ACK-{uuid4().hex.upper()}"
        record = {
            "acknowledgement_id": acknowledgement_id,
            "assignment_id": assignment["assignment_id"],
            "employee_id": _employee_id(employee_id),
            "asset_id": asset_id,
            "condition_received": condition,
            "notes": (notes or "").strip(),
            "acknowledged_at": datetime.now(timezone.utc).isoformat(),
        }
        db["asset_acknowledgements"][acknowledgement_id] = record
        audit = audit_service.new_audit_entry("ASSET_RECEIPT_ACKNOWLEDGED", employee_id,
                                               asset_id=asset_id, assignment_id=assignment["assignment_id"])
        db["audit_logs"][audit["audit_id"]] = audit
        return deepcopy(record)


def report_lost_or_stolen_asset(employee_id, asset_id, incident_type, description, reported_date=None):
    if incident_type not in {"Lost", "Stolen"}:
        raise ValueError("Incident type must be Lost or Stolen")
    if reported_date is not None and not isinstance(reported_date, date):
        raise ValueError("Reported date must be a valid date")
    return _submit(employee_id, "Lost or Stolen", description, asset_id,
                   {"incident_type": incident_type, "reported_date": (reported_date or date.today()).isoformat()})


def request_temporary_loan(employee_id, equipment_type, reason, needed_from, needed_until):
    equipment_type = _text(equipment_type, "Equipment type", 150)
    reason = _text(reason, "Reason")
    if not isinstance(needed_from, date) or not isinstance(needed_until, date):
        raise ValueError("Loan dates must be valid dates")
    if needed_until < needed_from:
        raise ValueError("Loan end date cannot be before start date")
    return _submit(employee_id, "Temporary Loan", reason, details={
        "equipment_type": equipment_type,
        "needed_from": needed_from.isoformat(),
        "needed_until": needed_until.isoformat(),
    })


def request_asset_return(employee_id, asset_id, condition, notes=""):
    if condition not in RETURN_CONDITIONS:
        raise ValueError("Condition must be Good, Fair, Poor or Damaged")
    return _submit(employee_id, "Return", notes or f"Employee requests return of asset in {condition} condition",
                   asset_id, {"condition_on_return": condition, "return_notes": (notes or "").strip()})


def submit_condition_feedback(employee_id, asset_id, condition, rating, comments):
    _, asset_id = _active_assignment(employee_id, asset_id)
    if condition not in RETURN_CONDITIONS:
        raise ValueError("Condition must be Good, Fair, Poor or Damaged")
    if isinstance(rating, bool) or not isinstance(rating, int) or not 1 <= rating <= 5:
        raise ValueError("Rating must be a whole number from 1 to 5")
    comments = _text(comments, "Feedback", 1000)
    feedback_id = f"FDB-{uuid4().hex.upper()}"
    with db_json.transaction() as db:
        record = {
            "feedback_id": feedback_id,
            "employee_id": _employee_id(employee_id),
            "asset_id": asset_id,
            "condition": condition,
            "rating": rating,
            "comments": comments,
            "submitted_at": datetime.now(timezone.utc).isoformat(),
        }
        db["asset_condition_feedback"][feedback_id] = record
        audit = audit_service.new_audit_entry("ASSET_CONDITION_FEEDBACK_SUBMITTED", employee_id,
                                               asset_id=asset_id, feedback_id=feedback_id)
        db["audit_logs"][audit["audit_id"]] = audit
        return deepcopy(record)


def get_my_requests(employee_id):
    employee_id = _employee_id(employee_id)
    with db_json.DB_LOCK:
        rows = [deepcopy(row) for row in db_json.DB["employee_requests"].values()
                if row.get("employee_id") == employee_id]
    return sorted(rows, key=lambda row: row["submitted_at"], reverse=True)


def list_employee_requests(status=None):
    if status is not None and status not in REQUEST_STATUSES:
        raise ValueError("Unknown request status")
    with db_json.DB_LOCK:
        rows = [deepcopy(row) for row in db_json.DB["employee_requests"].values()
                if status is None or row.get("status") == status]
    return sorted(rows, key=lambda row: row["submitted_at"], reverse=True)


def update_employee_request(request_id, status, review_notes, reviewed_by):
    request_id = _text(request_id, "Request ID", 100)
    if status not in REQUEST_STATUSES - {"Submitted"}:
        raise ValueError("Choose In Progress, Approved, Rejected or Completed")
    reviewed_by = _text(reviewed_by, "Reviewer ID", 100)
    review_notes = (review_notes or "").strip()
    with db_json.transaction() as db:
        record = db["employee_requests"].get(request_id)
        if record is None:
            raise EmployeeRequestNotFound("Employee request not found")
        if record.get("status") in {"Rejected", "Completed"}:
            raise EmployeeRequestConflict("A closed request cannot be changed")
        record["status"] = status
        record["review_notes"] = review_notes
        record["reviewed_by"] = reviewed_by
        record["updated_at"] = datetime.now(timezone.utc).isoformat()
        audit = audit_service.new_audit_entry("EMPLOYEE_REQUEST_UPDATED", reviewed_by,
                                               request_id=request_id, status=status)
        db["audit_logs"][audit["audit_id"]] = audit
        return deepcopy(record)
