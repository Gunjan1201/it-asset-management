
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from it_asset_management.database.auth import get_current_user
from it_asset_management.database.dependencies import get_db
from it_asset_management.models.asset_assignment import AssetAssignment
from it_asset_management.models.user import User
from it_asset_management.schemas.assignment import (
    AssignmentCreate,
    AssignmentResponse,
)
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

router = APIRouter(
    prefix="/api/v1/assignments",
    tags=["Assignments"],
)


@router.post(
    "/",
    response_model=AssignmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_assignment(
    assignment_data: AssignmentCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db),
):
    """Assign an available asset to an active employee."""

    try:
        return assign_asset(db, assignment_data)

    except AssetNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    except EmployeeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    except EmployeeInactiveError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error

    except AssetNotAvailableError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error


@router.get(
    "/",
    response_model=list[AssignmentResponse],
)
def get_assignments(
    current_user: Annotated[User, Depends(get_current_user)],
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    active_only: bool = False,
    db: Session = Depends(get_db),
):
    """Retrieve assignment history."""

    statement = select(AssetAssignment)

    if active_only:
        statement = statement.where(
            AssetAssignment.returned_at.is_(None)
        )

    statement = (
        statement.order_by(AssetAssignment.id)
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


@router.post(
    "/{assignment_id}/return",
    response_model=AssignmentResponse,
)
def return_assignment(
    assignment_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db),
):
    """Record the return of an assigned asset."""

    try:
        return return_asset(db, assignment_id)

    except AssignmentNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    except AssignmentAlreadyReturnedError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error
