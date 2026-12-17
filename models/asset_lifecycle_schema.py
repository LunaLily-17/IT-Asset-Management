"""Asset lifecycle inputs."""
"""US-05 return and transfer inputs."""
from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

NonBlank = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

DisposalMethod = Literal["Recycled", "Sold", "Destroyed", "Donated", "Returned to Vendor"]
MaintenanceType = Literal["Preventive", "Repair", "Upgrade", "Inspection"]
MaintenanceStatus = Literal["Scheduled", "In Progress", "Completed", "Cancelled"]
ReturnCondition = Literal["Good", "Fair", "Poor", "Damaged"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class AssetReturnRequest(_Strict):
    return_date: date | None = None
    condition_on_return: ReturnCondition
    notes: str | None = Field(default=None, max_length=2000)


class AssetTransferRequest(_Strict):
    to_employee_id: NonBlank
    transfer_date: date | None = None
    due_date: date | None = None
    condition_at_handover: str | None = Field(default=None, max_length=500)
    notes: str | None = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def check_dates(self):
        if self.due_date and self.transfer_date and self.due_date < self.transfer_date:
            raise ValueError("Due date cannot be before transfer date")
        return self


class AssetDisposalRequest(_Strict):
    action: Literal["Retire", "Dispose"]
    effective_date: date
    reason: NonBlank = Field(max_length=500)
    approval_reference: NonBlank | None = None
    disposal_method: DisposalMethod | None = None
    evidence_references: list[NonBlank] = Field(default_factory=list, max_length=20)
    notes: str | None = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def check_policy(self):
        if self.action == "Dispose":
            if not self.approval_reference:
                raise ValueError("Disposal needs an approval_reference")
            if not self.disposal_method:
                raise ValueError("Disposal needs a disposal_method")
            if not self.evidence_references:
                raise ValueError("Disposal needs at least one evidence reference")
        return self


class AssetUpdateRequest(_Strict):
    """Validate a partial edit of descriptive asset fields."""
    title: NonBlank | None = Field(default=None, max_length=150)
    location: NonBlank | None = Field(default=None, max_length=150)
    purchase_date: date | None = None
    supplier: NonBlank | None = None
    cost: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    manufacturer: NonBlank | None = None
    model: NonBlank | None = None
    warranty_expiry: date | None = None
    version: NonBlank | None = None

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set:
            raise ValueError("Provide at least one field to update")
        for required in ("title", "location", "version"):
            if required in self.model_fields_set and getattr(self, required) is None:
                raise ValueError(f"{required} cannot be cleared")
        return self


class MaintenanceCreateRequest(_Strict):
    maintenance_type: MaintenanceType
    description: NonBlank = Field(max_length=1000)
    status: MaintenanceStatus = "Scheduled"
    start_date: date
    completion_date: date | None = None
    vendor: NonBlank | None = None
    cost: float | None = Field(default=None, ge=0, allow_inf_nan=False)

    @model_validator(mode="after")
    def check_dates(self):
        if self.completion_date and self.completion_date < self.start_date:
            raise ValueError("Completion date cannot precede the start date")
        if self.status == "Completed" and self.completion_date is None:
            raise ValueError("A completed record needs a completion_date")
        if self.status == "Cancelled":
            raise ValueError("New maintenance cannot start as Cancelled")
        return self


class MaintenanceUpdateRequest(_Strict):
    status: Literal["In Progress", "Completed", "Cancelled"]
    completion_date: date | None = None
    notes: str | None = Field(default=None, max_length=1000)
