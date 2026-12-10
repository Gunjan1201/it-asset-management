from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class EmployeeBase(BaseModel):
    """Common fields shared by employee schemas."""

    employee_number: str = Field(min_length=2, max_length=30)
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    email: EmailStr
    department: str | None = Field(default=None, max_length=100)
    job_title: str | None = Field(default=None, max_length=100)
    is_active: bool = True


class EmployeeCreate(EmployeeBase):
    """Schema used when creating an employee."""


class EmployeeUpdate(BaseModel):
    """Schema used when updating an employee."""

    first_name: str | None = Field(default=None, min_length=1, max_length=50)
    last_name: str | None = Field(default=None, min_length=1, max_length=50)
    email: EmailStr | None = None
    department: str | None = Field(default=None, max_length=100)
    job_title: str | None = Field(default=None, max_length=100)
    is_active: bool | None = None

    @model_validator(mode="after")
    def validate_non_nullable_fields(self):
        required_fields = (
            "first_name",
            "last_name",
            "email",
            "is_active",
        )

        for field in required_fields:
            if (
                field in self.model_fields_set
                and getattr(self, field) is None
            ):
                raise ValueError(f"{field} cannot be null.")

        return self


class EmployeeResponse(EmployeeBase):
    """Schema returned when retrieving an employee."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime