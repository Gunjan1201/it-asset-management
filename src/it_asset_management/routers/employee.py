
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from it_asset_management.database.dependencies import get_db
from it_asset_management.database.permissions import (
    require_admin,
    require_it_access,
)
from it_asset_management.models.employee import Employee
from it_asset_management.models.user import User
from it_asset_management.schemas.employee import (
    EmployeeCreate,
    EmployeeResponse,
    EmployeeUpdate,
)

router = APIRouter(
    prefix="/api/v1/employees",
    tags=["Employees"],
)


@router.post(
    "/",
    response_model=EmployeeResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_employee(
    employee_data: EmployeeCreate,
    current_user: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    """Create a new employee."""

    employee = Employee(**employee_data.model_dump())

    db.add(employee)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Employee number or email already exists.",
        ) from None

    db.refresh(employee)

    return employee


@router.get(
    "/",
    response_model=list[EmployeeResponse],
)
def get_employees(
    current_user: Annotated[User, Depends(require_it_access)],
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    active_only: bool = False,
    department: str | None = Query(default=None, max_length=100),
    search: str | None = Query(default=None, max_length=100),
    db: Session = Depends(get_db),
):
    """Retrieve employees with pagination, filtering, and search."""

    statement = select(Employee)

    if active_only:
        statement = statement.where(Employee.is_active.is_(True))

    if department and department.strip():
        statement = statement.where(
            Employee.department.ilike(department.strip())
        )

    if search and search.strip():
        search_term = f"%{search.strip()}%"

        statement = statement.where(
            or_(
                Employee.employee_number.ilike(search_term),
                Employee.first_name.ilike(search_term),
                Employee.last_name.ilike(search_term),
                Employee.email.ilike(search_term),
                Employee.department.ilike(search_term),
                Employee.job_title.ilike(search_term),
            )
        )

    statement = statement.order_by(Employee.id).offset(skip).limit(limit)

    return list(db.scalars(statement).all())


@router.get(
    "/{employee_id}",
    response_model=EmployeeResponse,
)
def get_employee(
    employee_id: int,
    current_user: Annotated[User, Depends(require_it_access)],
    db: Session = Depends(get_db),
):
    """Retrieve an employee by ID."""

    employee = db.get(Employee, employee_id)

    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found.",
        )

    return employee


@router.patch(
    "/{employee_id}",
    response_model=EmployeeResponse,
)
def update_employee(
    employee_id: int,
    employee_data: EmployeeUpdate,
    current_user: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    """Update an existing employee."""

    employee = db.get(Employee, employee_id)

    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found.",
        )

    update_data = employee_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(employee, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Employee email already exists.",
        ) from None

    db.refresh(employee)

    return employee
