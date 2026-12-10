
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from it_asset_management.database.dependencies import get_db
from it_asset_management.database.permissions import (
    require_admin,
    require_it_access,
)
from it_asset_management.models.enums import AssetCategory, AssetStatus
from it_asset_management.models.user import User
from it_asset_management.schemas.asset import (
    AssetCreate,
    AssetResponse,
    AssetUpdate,
)
from it_asset_management.services.asset_service import (
    create_asset as create_asset_record,
)
from it_asset_management.services.asset_service import (
    delete_asset as delete_asset_record,
)
from it_asset_management.services.asset_service import (
    get_asset as get_asset_record,
)
from it_asset_management.services.asset_service import (
    get_assets as get_assets_records,
)
from it_asset_management.services.asset_service import (
    update_asset as update_asset_record,
)

router = APIRouter(
    prefix="/api/v1/assets",
    tags=["Assets"],
)


@router.post(
    "/",
    response_model=AssetResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_asset(
    asset_data: AssetCreate,
    current_user: Annotated[User, Depends(require_it_access)],
    db: Session = Depends(get_db),
):
    """Create a new asset."""
    try:
        return create_asset_record(db, asset_data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An asset with this asset tag already exists.",
        ) from None


@router.get(
    "/",
    response_model=list[AssetResponse],
)
def get_assets(
    current_user: Annotated[User, Depends(require_it_access)],
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    category: AssetCategory | None = None,
    status_filter: AssetStatus | None = Query(
        default=None,
        alias="status",
    ),
    search: str | None = Query(default=None, max_length=100),
    db: Session = Depends(get_db),
):
    """Retrieve assets with optional filters and pagination."""
    return get_assets_records(
        db=db,
        skip=skip,
        limit=limit,
        category=category,
        status=status_filter,
        search=search,
    )


@router.get(
    "/{asset_id}",
    response_model=AssetResponse,
)
def get_asset(
    asset_id: int,
    current_user: Annotated[User, Depends(require_it_access)],
    db: Session = Depends(get_db),
):
    """Retrieve a single asset by ID."""
    asset = get_asset_record(db, asset_id)

    if asset is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found.",
        )

    return asset


@router.put(
    "/{asset_id}",
    response_model=AssetResponse,
)
def update_asset(
    asset_id: int,
    asset_data: AssetUpdate,
    current_user: Annotated[User, Depends(require_it_access)],
    db: Session = Depends(get_db),
):
    """Update an existing asset."""
    asset = update_asset_record(db, asset_id, asset_data)

    if asset is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found.",
        )

    return asset


@router.delete(
    "/{asset_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_asset(
    asset_id: int,
    current_user: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    """Delete an existing asset."""
    deleted = delete_asset_record(db, asset_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found.",
        )

    return None
