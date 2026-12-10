from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AssignmentCreate(BaseModel):
    """Schema used when assigning an asset to an employee."""

    asset_id: int = Field(gt=0)
    employee_id: int = Field(gt=0)
    notes: str | None = Field(default=None, max_length=500)


class AssignmentResponse(BaseModel):
    """Schema returned when retrieving an asset assignment."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    asset_id: int
    employee_id: int
    assigned_at: datetime
    returned_at: datetime | None
    notes: str | None
