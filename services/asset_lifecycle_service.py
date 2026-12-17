"""Atomic asset updates and lifecycle operations."""
from copy import deepcopy
from datetime import date, datetime, timezone
from uuid import uuid4

from database import db_json
from models.asset_lifecycle_schema import (
    AssetDisposalRequest, AssetReturnRequest, AssetTransferRequest, AssetUpdateRequest,
    MaintenanceCreateRequest, MaintenanceUpdateRequest,
)
from models.asset_schema import AssetAssignment
from services import audit_service
from services.asset_service import (
    AssetAssignmentConflict,
    AssetAssignmentNotFound,
    EmployeeNotEligible,
    EmployeeNotFound,
    find_active_assignment,
    find_assignment_asset,
)

HARDWARE_ONLY_FIELDS = {"manufacturer", "model", "warranty_expiry"}
SOFTWARE_ONLY_FIELDS = {"version"}
OPEN_MAINTENANCE = {"Scheduled", "In Progress"}
MAINTENANCE_FLOW = {
    "Scheduled": {"In Progress", "Completed", "Cancelled"},
    "In Progress": {"Completed", "Cancelled"},
    "Completed": set(),
    "Cancelled": set(),
}
GOOD_RETURN_CONDITIONS = {"Good", "Fair"}


class WorkflowConflict(AssetAssignmentConflict):
    """The asset cannot enter the requested state."""


GOOD_RETURN_CONDITIONS = {"Good", "Fair"}


class AssetNotFound(AssetAssignmentNotFound):
    """The asset does not exist."""


class RecordNotFound(LookupError):
    """The maintenance record does not belong to this asset."""


def _now() -> datetime:
    """Current time in UTC, so stored timestamps sort correctly whatever the server's time zone."""
    return datetime.now(timezone.utc)


def _require_asset(asset_id: str) -> dict:
    """Return the live asset record (not a copy, so callers can edit it) or raise AssetNotFound."""
    asset = find_assignment_asset(asset_id)
    if asset is None:
        raise AssetNotFound("Asset not found")
    return asset


def _audit(db: dict, event_type: str, performed_by, **details) -> None:
    """Add an audit entry inside the caller's transaction, so it is saved (or rolled back) with the
    change.
    """
    entry = audit_service.new_audit_entry(event_type, performed_by, **details)
    db["audit_logs"][entry["audit_id"]] = entry


def _record_return_status(db, asset, new_status, actor, condition, when):
    history_id = f"HIS-{uuid4().hex[:12].upper()}"
    db["asset_status_history"][history_id] = {
        "history_id": history_id,
        "asset_id": asset["asset_id"],
        "previous_status": asset.get("status"),
        "new_status": new_status,
        "source": source,
        "reason": f"Returned in {condition} condition",
        "changed_by": str(actor) if actor is not None else None,
        "changed_at": when,
        "source": "return",
    }
    asset["status"] = new_status
    asset["updated_at"] = when


def validate_return(assignment_date: date, return_date: date) -> None:
    """A return (or transfer) can't be dated before the asset was handed out."""
    if return_date < assignment_date:
        raise ValueError("Return date cannot be before the assignment date")


def status_after_return(condition: str) -> str:
    """Good or Fair returns go straight back into stock; Poor or Damaged ones need checking first.
    """
    return "Available" if condition in GOOD_RETURN_CONDITIONS else "Under Maintenance"


def _close_assignment(asset, assignment, *, closed_status, close_date, condition, notes, actor, when):
    """End an assignment (Returned or Transferred). The record is kept for the custody trail (#34).
    """
    assignment["status"] = closed_status
    assignment["return_date"] = close_date.isoformat()
    assignment["condition_on_return"] = condition
    assignment["return_notes"] = notes
    assignment["closed_by"] = str(actor)
    assignment["closed_at"] = when
    asset["assigned_employee_id"] = None


def record_return(asset_id: str, return_date: date | None, condition: str, notes, performed_by) -> dict:
    """Close the active assignment and set the asset's status from its condition (#6)."""
    if not str(performed_by or "").strip():
        raise PermissionError("Authenticated Asset Manager is required")
    request = AssetReturnRequest(return_date=return_date, condition_on_return=condition, notes=notes)
    notes = request.notes
    with db_json.transaction() as db:
        asset = _require_asset(asset_id)
        assignment = find_active_assignment(asset_id)
        if assignment is None:
            # Also what a second (duplicate) return gets, so no second event is written.
            raise AssetAssignmentNotFound("No active assignment found")
        now = _now()
        return_date = return_date or now.date()
        validate_return(date.fromisoformat(assignment["assignment_date"]), return_date)
        when = now.isoformat()
        _close_assignment(asset, assignment, closed_status="Returned", close_date=return_date,
                          condition=condition, notes=notes, actor=performed_by, when=when)
        new_status = status_after_return(condition)
        _set_status(db, asset, new_status, performed_by, f"Returned in {condition} condition", "return", when)
        _record_return_status(db, asset, new_status, performed_by, condition, when)
        _audit(db, "ASSET_RETURNED", performed_by, asset_id=asset_id,
               assignment_id=assignment["assignment_id"], employee_id=assignment["employee_id"],
               condition=condition)
        return deepcopy(assignment)


def _check_transfer_target(db: dict, current_assignment: dict, to_employee_id: str) -> None:
    """The new holder must be a different, existing and active employee."""
    if current_assignment["employee_id"] == to_employee_id:
        raise AssetAssignmentConflict("Asset is already assigned to that employee")
    employee = db["employees"].get(to_employee_id)
    if employee is None:
        raise EmployeeNotFound("Employee not found")
    if employee.get("status") != "Active":
        raise EmployeeNotEligible("Employee is not eligible for assignment")


def _new_assignment_record(asset_id: str, request, start_date: date, performed_by, when: str) -> dict:
    """Build the receiving employee's assignment in the same shape as asset_service.assign_asset
    uses.
    """
    return AssetAssignment(
        # Full-length hex, matching the IDs that assign_asset already creates.
        assignment_id=f"ASG-{uuid4().hex.upper()}",
        asset_id=asset_id,
        employee_id=request.to_employee_id,
        assignment_date=start_date.isoformat(),
        due_date=request.due_date.isoformat() if request.due_date else None,
        condition_at_handover=request.condition_at_handover,
        notes=request.notes,
        status="Active",
        assigned_by=str(performed_by),
        created_at=when,
    ).to_dict()


def transfer_asset(asset_id: str, request: AssetTransferRequest, performed_by) -> dict:
    """Move an assigned asset to another employee (#6) in one step.

    Closing the old assignment and opening the new one happen in the same
    transaction, so the asset is never left with no holder or with two.
    """
    if not str(performed_by or "").strip():
        raise PermissionError("Authenticated Asset Manager is required")
    with db_json.transaction() as db:
        asset = _require_asset(asset_id)
        current = find_active_assignment(asset_id)
        if current is None:
            raise AssetAssignmentNotFound("No active assignment found")
        _check_transfer_target(db, current, request.to_employee_id)

        now = _now()
        transfer_date = request.transfer_date or now.date()
        if request.due_date and request.due_date < transfer_date:
            raise ValueError("Due date cannot be before transfer date")
        validate_return(date.fromisoformat(current["assignment_date"]), transfer_date)
        when = now.isoformat()
        _close_assignment(asset, current, closed_status="Transferred", close_date=transfer_date,
                          condition=request.condition_at_handover, notes=request.notes,
                          actor=performed_by, when=when)

        new_assignment = _new_assignment_record(asset_id, request, transfer_date, performed_by, when)
        db["asset_assignments"][new_assignment["assignment_id"]] = new_assignment
        asset["assigned_employee_id"] = request.to_employee_id
        asset["updated_at"] = when
        _audit(db, "ASSET_TRANSFERRED", performed_by, asset_id=asset_id,
               from_employee_id=current["employee_id"], employee_id=request.to_employee_id,
               assignment_id=new_assignment["assignment_id"],
               previous_assignment_id=current["assignment_id"])
        return {"closed_assignment": deepcopy(current), "new_assignment": deepcopy(new_assignment)}



def check_disposal_allowed(status: str, action: str, has_active_assignment: bool,
                           has_open_maintenance: bool) -> None:
    if has_active_assignment:
        raise WorkflowConflict("Close the active assignment before retiring or disposing")
    if status == "Disposed":
        raise WorkflowConflict("Asset is already disposed")
    if action == "Retire" and status == "Retired":
        raise WorkflowConflict("Asset is already retired")
    if has_open_maintenance:
        raise WorkflowConflict("Close open maintenance records first")


def _has_open_maintenance(db: dict, asset_id: str) -> bool:
    return any(r["asset_id"] == asset_id and r["status"] in OPEN_MAINTENANCE
               for r in db["maintenance_records"].values())


def retire_or_dispose(asset_id: str, request: AssetDisposalRequest, performed_by) -> dict:
    """Retire or dispose of an asset (#3) and keep a record with the approval and evidence."""
    with db_json.transaction() as db:
        asset = _require_asset(asset_id)
        check_disposal_allowed(asset.get("status"), request.action,
                               find_active_assignment(asset_id) is not None,
                               _has_open_maintenance(db, asset_id))
        when = _now().isoformat()
        new_status = "Retired" if request.action == "Retire" else "Disposed"
        record_id = f"RET-{uuid4().hex[:12].upper()}"
        record = {
            "retirement_id": record_id,
            "asset_id": asset_id,
            "action": request.action,
            "previous_status": asset.get("status"),
            "effective_date": request.effective_date.isoformat(),
            "reason": request.reason,
            "approval_reference": request.approval_reference,
            "disposal_method": request.disposal_method,
            "evidence_references": list(request.evidence_references),
            "notes": request.notes,
            "recorded_by": str(performed_by),
            "recorded_at": when,
        }
        db["asset_retirements"][record_id] = record
        _set_status(db, asset, new_status, performed_by, request.reason, "disposal", when)
        _audit(db, "ASSET_RETIRED" if request.action == "Retire" else "ASSET_DISPOSED",
               performed_by, asset_id=asset_id, retirement_id=record_id)
        return deepcopy(record)


def get_disposal_records(asset_id: str) -> list[dict]:
    with db_json.DB_LOCK:
        _require_asset(asset_id)
        items = [deepcopy(r) for r in db_json.DB["asset_retirements"].values() if r["asset_id"] == asset_id]
    return sorted(items, key=lambda r: r["recorded_at"])


def update_asset(asset_id: str, changes: dict, performed_by) -> dict:
    """Apply validated edits and audit changed values in one transaction."""
    changes = AssetUpdateRequest.model_validate(changes).model_dump(exclude_unset=True, mode="json")
    with db_json.transaction() as db:
        asset = _require_asset(asset_id)
        if asset.get("status") == "Disposed":
            raise WorkflowConflict("Disposed assets cannot be edited")

        category = asset.get("category")
        invalid_fields = (SOFTWARE_ONLY_FIELDS if category == "Hardware" else HARDWARE_ONLY_FIELDS) & changes.keys()
        if invalid_fields:
            raise ValueError(f"Fields not valid for {category} assets: {sorted(invalid_fields)}")

        if category == "Hardware" and asset.get("asset_type") != "Virtual Machine":
            for field in ("manufacturer", "model"):
                if not changes.get(field, asset.get(field)):
                    raise ValueError(f"Physical hardware requires {field}")

        changed = {}
        for field, value in changes.items():
            if asset.get(field) != value:
                changed[field] = {"old": asset.get(field), "new": value}
                asset[field] = value

        if changed:
            asset["updated_at"] = _now().isoformat()
            _audit(db, "ASSET_UPDATED", performed_by, asset_id=asset_id, changes=changed)
        return deepcopy(asset)


def _start_maintenance(db, asset, actor, when):
    """Work in progress takes the asset out of use, but it must be returned by its holder first."""
    if asset.get("status") == "Assigned":
        raise WorkflowConflict("Return the asset before starting in-progress maintenance")
    if asset["status"] != "Under Maintenance":
        _set_status(db, asset, "Under Maintenance", actor, "Maintenance in progress", "maintenance", when)


def _release_if_no_work_in_progress(db, asset, actor, when):
    """Put the asset back to Available once no other maintenance record is still In Progress."""
    still_open = any(
        r["asset_id"] == asset["asset_id"] and r["status"] == "In Progress"
        for r in db["maintenance_records"].values()
    )
    if asset.get("status") == "Under Maintenance" and not still_open:
        _set_status(db, asset, "Available", actor, "Maintenance finished", "maintenance", when)


def add_maintenance(asset_id: str, request: MaintenanceCreateRequest, performed_by) -> dict:
    """Record planned or ongoing maintenance or a repair."""
    with db_json.transaction() as db:
        asset = _require_asset(asset_id)
        if asset.get("status") in {"Retired", "Disposed"}:
            raise WorkflowConflict("Retired or disposed assets cannot be scheduled for maintenance")
        when = _now().isoformat()
        maintenance_id = f"MNT-{uuid4().hex[:12].upper()}"
        while maintenance_id in db["maintenance_records"]:
            maintenance_id = f"MNT-{uuid4().hex[:12].upper()}"
        record = {
            "maintenance_id": maintenance_id,
            "asset_id": asset_id,
            "maintenance_type": request.maintenance_type,
            "description": request.description,
            "status": request.status,
            "start_date": request.start_date.isoformat(),
            "completion_date": request.completion_date.isoformat() if request.completion_date else None,
            "vendor": request.vendor,
            "cost": request.cost,
            "notes": [],
            "recorded_by": str(performed_by),
            "created_at": when,
            "updated_at": when,
        }
        if request.status == "In Progress":
            _start_maintenance(db, asset, performed_by, when)
        db["maintenance_records"][maintenance_id] = record
        _audit(db, "MAINTENANCE_RECORDED", performed_by, asset_id=asset_id,
               maintenance_id=maintenance_id, status=request.status)
        return deepcopy(record)


def update_maintenance(asset_id: str, maintenance_id: str,
                       request: MaintenanceUpdateRequest, performed_by) -> dict:
    """Validate the transition and update the asset and maintenance history together."""
    with db_json.transaction() as db:
        asset = _require_asset(asset_id)
        record = db["maintenance_records"].get(maintenance_id)
        if record is None or record["asset_id"] != asset_id:
            raise RecordNotFound("Maintenance record not found")
        if request.status not in MAINTENANCE_FLOW[record["status"]]:
            raise WorkflowConflict(f"Maintenance cannot move from {record['status']} to {request.status}")
        now = _now()
        when = now.isoformat()
        if request.status == "Completed":
            completion = request.completion_date or now.date()
            if completion < date.fromisoformat(record["start_date"]):
                raise ValueError("Completion date cannot precede the start date")
            record["completion_date"] = completion.isoformat()
        previous = record["status"]
        record["status"] = request.status
        record["updated_at"] = when
        if request.notes:
            record["notes"].append({"note": request.notes, "by": str(performed_by), "at": when})
        if request.status == "In Progress":
            _start_maintenance(db, asset, performed_by, when)
        elif previous == "In Progress" or request.status == "Completed":
            _release_if_no_work_in_progress(db, asset, performed_by, when)
        _audit(db, "MAINTENANCE_UPDATED", performed_by, asset_id=asset_id,
               maintenance_id=maintenance_id, previous_status=previous, status=request.status)
        return deepcopy(record)


def get_maintenance_history(asset_id: str) -> list[dict]:
    with db_json.DB_LOCK:
        _require_asset(asset_id)
        items = [deepcopy(r) for r in db_json.DB["maintenance_records"].values() if r["asset_id"] == asset_id]
    return sorted(items, key=lambda r: (r["start_date"], r["created_at"]))
