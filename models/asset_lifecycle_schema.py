"""Asset lifecycle inputs."""
"""US-05 return and transfer inputs."""
from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

NonBlank = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

DisposalMethod = Literal["Recycled", "Sold", "Destroyed", "Donated", "Returned to Vendor"]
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
