
from datetime import datetime

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from it_asset_management.database.connection import Base
from it_asset_management.models.asset import Asset
from it_asset_management.models.asset_assignment import AssetAssignment
from it_asset_management.models.employee import Employee
from it_asset_management.models.enums import AssetCategory, AssetStatus
from it_asset_management.schemas.assignment import AssignmentCreate
from it_asset_management.services.assignment_service import (
    AssetNotAvailableError,
    AssetNotFoundError,
    AssignmentAlreadyReturnedError,
    AssignmentNotFoundError,
    EmployeeInactiveError,
    EmployeeNotFoundError,
    assign_asset,
    return_asset,
)


@pytest.fixture
def db_session(tmp_path):
    database_file = tmp_path / "test_assignment_service.db"

    test_engine = create_engine(
        f"sqlite:///{database_file}",
    )

    Base.metadata.create_all(bind=test_engine)

    TestSession = sessionmaker(
        bind=test_engine,
        expire_on_commit=False,
    )

    with TestSession() as session:
        yield session

    test_engine.dispose()


@pytest.fixture
def employee(db_session):
    employee = Employee(
        employee_number="EMP-2001",
        first_name="John",
        last_name="Smith",
        email="john.smith@company.com",
        department="IT",
        job_title="IT Technician",
    )

    db_session.add(employee)
    db_session.commit()
    db_session.refresh(employee)

    return employee


@pytest.fixture
def asset(db_session):
    asset = Asset(
        asset_tag="IT-LAP-601",
        name="Dell Latitude 5450",
        category=AssetCategory.LAPTOP,
        manufacturer="Dell",
        status=AssetStatus.AVAILABLE,
    )

    db_session.add(asset)
    db_session.commit()
    db_session.refresh(asset)

    return asset


def test_assign_asset_successfully(db_session, asset, employee):
    assignment_data = AssignmentCreate(
        asset_id=asset.id,
        employee_id=employee.id,
        notes="Issued during onboarding.",
    )

    assignment = assign_asset(db_session, assignment_data)

    assert assignment.id is not None
    assert assignment.asset_id == asset.id
    assert assignment.employee_id == employee.id
    assert assignment.returned_at is None

    db_session.refresh(asset)

    assert asset.status == AssetStatus.ASSIGNED


def test_cannot_assign_nonexistent_asset(db_session, employee):
    assignment_data = AssignmentCreate(
        asset_id=999,
        employee_id=employee.id,
    )

    with pytest.raises(AssetNotFoundError):
        assign_asset(db_session, assignment_data)


def test_cannot_assign_to_nonexistent_employee(db_session, asset):
    assignment_data = AssignmentCreate(
        asset_id=asset.id,
        employee_id=999,
    )

    with pytest.raises(EmployeeNotFoundError):
        assign_asset(db_session, assignment_data)


def test_cannot_assign_asset_to_inactive_employee(
    db_session,
    asset,
    employee,
):
    employee.is_active = False
    db_session.commit()

    assignment_data = AssignmentCreate(
        asset_id=asset.id,
        employee_id=employee.id,
    )

    with pytest.raises(EmployeeInactiveError):
        assign_asset(db_session, assignment_data)


def test_cannot_assign_already_assigned_asset(
    db_session,
    asset,
    employee,
):
    first_assignment = AssignmentCreate(
        asset_id=asset.id,
        employee_id=employee.id,
    )

    assign_asset(db_session, first_assignment)

    second_assignment = AssignmentCreate(
        asset_id=asset.id,
        employee_id=employee.id,
    )

    with pytest.raises(AssetNotAvailableError):
        assign_asset(db_session, second_assignment)


def test_return_asset_successfully(db_session, asset, employee):
    assignment = assign_asset(
        db_session,
        AssignmentCreate(
            asset_id=asset.id,
            employee_id=employee.id,
        ),
    )

    returned_assignment = return_asset(
        db_session,
        assignment.id,
    )

    assert returned_assignment.returned_at is not None
    assert isinstance(returned_assignment.returned_at, datetime)

    db_session.refresh(asset)

    assert asset.status == AssetStatus.AVAILABLE


def test_cannot_return_nonexistent_assignment(db_session):
    with pytest.raises(AssignmentNotFoundError):
        return_asset(db_session, 999)


def test_cannot_return_asset_twice(db_session, asset, employee):
    assignment = assign_asset(
        db_session,
        AssignmentCreate(
            asset_id=asset.id,
            employee_id=employee.id,
        ),
    )

    return_asset(db_session, assignment.id)

    with pytest.raises(AssignmentAlreadyReturnedError):
        return_asset(db_session, assignment.id)


def test_returned_asset_can_be_assigned_again(
    db_session,
    asset,
    employee,
):
    first_assignment = assign_asset(
        db_session,
        AssignmentCreate(
            asset_id=asset.id,
            employee_id=employee.id,
        ),
    )

    return_asset(db_session, first_assignment.id)

    second_assignment = assign_asset(
        db_session,
        AssignmentCreate(
            asset_id=asset.id,
            employee_id=employee.id,
        ),
    )

    assert second_assignment.id != first_assignment.id
    assert second_assignment.returned_at is None

    assignments = db_session.scalars(
        select(AssetAssignment).where(
            AssetAssignment.asset_id == asset.id,
        )
    ).all()

    assert len(assignments) == 2
    assert sum(
        assignment.returned_at is None
        for assignment in assignments
    ) == 1
