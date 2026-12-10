from datetime import UTC

import pytest
from pydantic import ValidationError

from it_asset_management.schemas.employee import (
    EmployeeCreate,
    EmployeeResponse,
    EmployeeUpdate,
)


def test_create_valid_employee():
    employee = EmployeeCreate(
        employee_number="EMP-1001",
        first_name="John",
        last_name="Smith",
        email="john.smith@company.com",
        department="Engineering",
        job_title="Software Engineer",
    )

    assert employee.employee_number == "EMP-1001"
    assert employee.email == "john.smith@company.com"
    assert employee.is_active is True


def test_employee_optional_fields_default_to_none():
    employee = EmployeeCreate(
        employee_number="EMP-1002",
        first_name="Sarah",
        last_name="Lee",
        email="sarah.lee@company.com",
    )

    assert employee.department is None
    assert employee.job_title is None


def test_invalid_employee_email_is_rejected():
    with pytest.raises(ValidationError):
        EmployeeCreate(
            employee_number="EMP-1003",
            first_name="John",
            last_name="Smith",
            email="invalid-email",
        )


def test_employee_number_cannot_be_empty():
    with pytest.raises(ValidationError):
        EmployeeCreate(
            employee_number="",
            first_name="John",
            last_name="Smith",
            email="john.smith@company.com",
        )


def test_employee_update_allows_partial_data():
    update = EmployeeUpdate(department="IT")

    assert update.department == "IT"
    assert update.first_name is None


def test_employee_update_rejects_null_first_name():
    with pytest.raises(ValidationError):
        EmployeeUpdate(first_name=None)


def test_employee_response_from_attributes():
    from datetime import datetime

    class FakeEmployee:
        id = 1
        employee_number = "EMP-1004"
        first_name = "Alex"
        last_name = "Brown"
        email = "alex.brown@company.com"
        department = "IT"
        job_title = "IT Technician"
        is_active = True
        created_at = datetime.now(UTC)

    response = EmployeeResponse.model_validate(FakeEmployee())

    assert response.id == 1
    assert response.employee_number == "EMP-1004"
    assert response.email == "alex.brown@company.com"
