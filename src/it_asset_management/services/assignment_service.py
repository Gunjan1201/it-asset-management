
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from it_asset_management.models.asset import Asset
from it_asset_management.models.asset_assignment import AssetAssignment
from it_asset_management.models.employee import Employee
from it_asset_management.models.enums import AssetStatus
from it_asset_management.schemas.assignment import AssignmentCreate


class AssignmentServiceError(Exception):
    """Base exception for assignment-related errors."""


class AssetNotFoundError(AssignmentServiceError):
    """Raised when an asset does not exist."""


class EmployeeNotFoundError(AssignmentServiceError):
    """Raised when an employee does not exist."""


class EmployeeInactiveError(AssignmentServiceError):
    """Raised when an inactive employee receives an assignment."""


class AssetNotAvailableError(AssignmentServiceError):
    """Raised when an asset is not available for assignment."""


class AssignmentNotFoundError(AssignmentServiceError):
    """Raised when an assignment does not exist."""


class AssignmentAlreadyReturnedError(AssignmentServiceError):
    """Raised when an assignment has already been returned."""


def assign_asset(
    db: Session,
    assignment_data: AssignmentCreate,
) -> AssetAssignment:
    """Assign an available asset to an active employee."""

    asset = db.get(Asset, assignment_data.asset_id)

    if asset is None:
        raise AssetNotFoundError("Asset not found.")

    employee = db.get(Employee, assignment_data.employee_id)

    if employee is None:
        raise EmployeeNotFoundError("Employee not found.")

    if not employee.is_active:
        raise EmployeeInactiveError(
            "Cannot assign an asset to an inactive employee."
        )

    if asset.status != AssetStatus.AVAILABLE:
        raise AssetNotAvailableError(
            "Asset is not available for assignment."
        )

    active_assignment = db.scalar(
        select(AssetAssignment).where(
            AssetAssignment.asset_id == asset.id,
            AssetAssignment.returned_at.is_(None),
        )
    )

    if active_assignment is not None:
        raise AssetNotAvailableError(
            "Asset already has an active assignment."
        )

    assignment = AssetAssignment(
        asset_id=asset.id,
        employee_id=employee.id,
        notes=assignment_data.notes,
    )

    asset.status = AssetStatus.ASSIGNED

    db.add(assignment)
    db.commit()
    db.refresh(assignment)

    return assignment


def return_asset(
    db: Session,
    assignment_id: int,
) -> AssetAssignment:
    """Record the return of an assigned asset."""

    assignment = db.get(AssetAssignment, assignment_id)

    if assignment is None:
        raise AssignmentNotFoundError("Assignment not found.")

    if assignment.returned_at is not None:
        raise AssignmentAlreadyReturnedError(
            "This asset has already been returned."
        )

    assignment.returned_at = datetime.now(UTC)
    assignment.asset.status = AssetStatus.AVAILABLE

    db.commit()
    db.refresh(assignment)

    return assignment
