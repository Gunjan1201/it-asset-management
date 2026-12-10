from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from it_asset_management.schemas.assignment import (
    AssignmentCreate,
    AssignmentResponse,
)


def test_create_valid_assignment():
    assignment = AssignmentCreate(
        asset_id=1,
        employee_id=1,
        notes="Issued during onboarding.",
    )

    assert assignment.asset_id == 1
    assert assignment.employee_id == 1
    assert assignment.notes == "Issued during onboarding."


def test_assignment_notes_are_optional():
    assignment = AssignmentCreate(
        asset_id=2,
        employee_id=3,
    )

    assert assignment.notes is None


def test_assignment_rejects_invalid_asset_id():
    with pytest.raises(ValidationError):
        AssignmentCreate(
            asset_id=0,
            employee_id=1,
        )


def test_assignment_rejects_invalid_employee_id():
    with pytest.raises(ValidationError):
        AssignmentCreate(
            asset_id=1,
            employee_id=-1,
        )


def test_assignment_response_from_attributes():
    class FakeAssignment:
        id = 1
        asset_id = 10
        employee_id = 20
        assigned_at = datetime.now(UTC)
        returned_at = None
        notes = "Issued during onboarding."

    response = AssignmentResponse.model_validate(FakeAssignment())

    assert response.id == 1
    assert response.asset_id == 10
    assert response.employee_id == 20
    assert response.returned_at is None
